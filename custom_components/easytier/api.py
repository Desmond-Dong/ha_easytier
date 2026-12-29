"""Minimal async client for the EasyTier standalone RPC portal (TCP 15888).

EasyTier exposes an internal RPC portal (default port 15888, v2.6.4) that
speaks a custom framed protobuf protocol.  This module implements just enough
of it to read node / peer / route information, without any third-party
dependency (protobuf wire format is encoded and decoded by hand).

Frame layout (all integers little endian)::

    u32 length
    PeerManagerHeader (16 bytes): <IIBBBBI
        from_peer=1, to_peer=1, packet_type (8=request, 9=response),
        flags=0, forward=1, reserved=0, payload_len
    RpcPacket (protobuf)

RpcPacket fields::

    1  from_peer (uint32)
    2  to_peer (uint32)
    3  transaction_id (uint32)
    4  descriptor { 2 proto_name, 3 service_name, 4 method_index (1-based) }
    5  body (bytes)        request: RpcRequest, response: RpcResponse
    6  is_request (bool)
    7  total_pieces (uint32)
    8  piece_idx (uint32)
    10 compression_info { 1 algo, 2 accepted }  (1 = None)

Large responses are split into multiple RpcPacket pieces and reassembled here
before parsing the RpcResponse.  The integration announces no compression, so
compressed payloads are treated as unsupported.

RpcRequest  { 2 request_bytes, 3 timeout_ms }
RpcResponse { 1 response_bytes, 2 error, 3 runtime_us }

Read-only service methods used (EasyTier v2.6.4 proto definitions)::

    WebClientService/5      ListNetworkInstance      -> repeated UUID inst_ids
    WebClientService/8      ListNetworkInstanceMeta  -> NetworkMeta
    PeerManageRpc/7         ShowNodeInfo             -> NodeInfo
    PeerManageRpc/1         ListPeer                 -> repeated PeerInfo
    PeerManageRpc/2         ListPublicIpv6Info       -> PublicIpv6Info
    PeerManageRpc/3         ListRoute                -> repeated Route
    PeerManageRpc/5         ListForeignNetwork       -> foreign networks (local)
    PeerManageRpc/6         ListGlobalForeignNetwork -> foreign networks (global)
    PeerManageRpc/8         GetForeignNetworkSummary -> foreign network summary
    ConnectorManageRpc/1    ListConnector            -> repeated Connector
    MappedListenerManageRpc/1 ListMappedListener     -> repeated Url
    VpnPortalRpc/1          GetVpnPortalInfo         -> VpnPortalInfo (client
                                                       config is never stored)
    TcpProxyRpc/1           ListTcpProxyEntry        -> repeated TcpProxyEntry
                                                       (one per client domain)
    AclManageRpc/1          GetAclStats               -> AclStats
    AclManageRpc/2          GetWhitelist              -> AclWhitelist
    PortForwardManageRpc/1  ListPortForward           -> repeated PortForwardInfo
    StatsRpc/1              GetStats                  -> repeated MetricSnapshot

Sensitive data is intentionally never parsed or stored: NodeInfo.config,
network secrets, VPN client configs / keys, connection noise public keys,
foreign-network secret digests and trusted public keys.
"""

from __future__ import annotations

import asyncio
import ipaddress
import struct
import tomllib
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass

_HEADER = struct.Struct("<IIBBBBI")
_PACKET_TYPE_REQUEST = 8
_PACKET_TYPE_RESPONSE = 9
_RPC_TIMEOUT_MS = 5000
_MAX_FRAME = 16 * 1024 * 1024
# EasyTier's own PacketMerger accepts at most this many response pieces.
_MAX_RPC_PIECES = 32 * 1024
_COMPRESSION_ALGO_INVALID = 0
_COMPRESSION_ALGO_NONE = 1
# TcpProxyRpc is registered once per transport/client domain.
TCP_PROXY_DOMAINS = ("tcp", "kcp_src", "kcp_dst", "quic_src", "quic_dst")


class EasyTierError(Exception):
    """Base error for the EasyTier client."""


class EasyTierConnectionError(EasyTierError):
    """Could not connect to or read from the RPC portal."""


class EasyTierProtocolError(EasyTierError):
    """The RPC portal returned something unexpected."""


# ---------------------------------------------------------------------------
# protobuf wire format helpers
# ---------------------------------------------------------------------------


def _varint(value: int) -> bytes:
    value &= 0xFFFFFFFFFFFFFFFF
    out = bytearray()
    while True:
        byte = value & 0x7F
        value >>= 7
        if value:
            out.append(byte | 0x80)
        else:
            out.append(byte)
            return bytes(out)


def _tag(field_number: int, wire_type: int) -> bytes:
    return _varint((field_number << 3) | wire_type)


def _uint(field_number: int, value: int) -> bytes:
    return _tag(field_number, 0) + _varint(value)


def _bytes(field_number: int, payload: bytes) -> bytes:
    return _tag(field_number, 2) + _varint(len(payload)) + payload


def _string(field_number: int, value: str) -> bytes:
    return _bytes(field_number, value.encode())


def _parse_fields(data: bytes) -> list[tuple[int, int | bytes]]:
    """Decode a protobuf message into a list of (field_number, value)."""
    fields: list[tuple[int, int | bytes]] = []
    pos = 0
    length = len(data)
    while pos < length:
        key = 0
        shift = 0
        while True:
            if pos >= length:
                raise EasyTierProtocolError("truncated varint key")
            byte = data[pos]
            pos += 1
            key |= (byte & 0x7F) << shift
            shift += 7
            if not byte & 0x80:
                break
        field_number = key >> 3
        wire_type = key & 0x07
        if wire_type == 0:  # varint
            value = 0
            shift = 0
            while True:
                if pos >= length:
                    raise EasyTierProtocolError("truncated varint value")
                byte = data[pos]
                pos += 1
                value |= (byte & 0x7F) << shift
                shift += 7
                if not byte & 0x80:
                    break
            fields.append((field_number, value))
        elif wire_type == 1:  # fixed64
            if pos + 8 > length:
                raise EasyTierProtocolError("truncated fixed64")
            fields.append((field_number, data[pos : pos + 8]))
            pos += 8
        elif wire_type == 2:  # length delimited
            size = 0
            shift = 0
            while True:
                if pos >= length:
                    raise EasyTierProtocolError("truncated length")
                byte = data[pos]
                pos += 1
                size |= (byte & 0x7F) << shift
                shift += 7
                if not byte & 0x80:
                    break
            if pos + size > length:
                raise EasyTierProtocolError("truncated length-delimited field")
            fields.append((field_number, data[pos : pos + size]))
            pos += size
        elif wire_type == 5:  # fixed32
            if pos + 4 > length:
                raise EasyTierProtocolError("truncated fixed32")
            fields.append((field_number, data[pos : pos + 4]))
            pos += 4
        else:
            raise EasyTierProtocolError(f"unsupported wire type {wire_type}")
    return fields


def _first(fields: list[tuple[int, int | bytes]], number: int, default=None):
    for field_number, value in fields:
        if field_number == number:
            return value
    return default


def _all(fields: list[tuple[int, int | bytes]], number: int) -> list:
    return [value for field_number, value in fields if field_number == number]


def _as_int(value, default: int = 0) -> int:
    return value if isinstance(value, int) else default


def _as_str(value, default: str = "") -> str:
    if isinstance(value, bytes):
        return value.decode(errors="replace")
    return default


def _as_float(value, default: float = 0.0) -> float:
    if isinstance(value, bytes) and len(value) == 4:
        return struct.unpack("<f", value)[0]
    return default


def _optional_int(fields: list[tuple[int, int | bytes]], number: int) -> int | None:
    value = _first(fields, number)
    return value if isinstance(value, int) else None


def uuid_to_str(raw: bytes) -> str:
    """Format a common.UUID message as a canonical UUID string."""
    fields = _parse_fields(raw)
    parts = [_as_int(_first(fields, index), 0) for index in (1, 2, 3, 4)]
    return (
        f"{parts[0]:08x}-{parts[1] >> 16:04x}-{parts[1] & 0xFFFF:04x}-"
        f"{parts[2] >> 16:04x}-{parts[2] & 0xFFFF:04x}{parts[3]:08x}"
    )


# ---------------------------------------------------------------------------
# data models
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class NodeInfo:
    """NodeInfo message (ShowNodeInfo)."""

    peer_id: int
    hostname: str
    ipv4: str
    inst_id: str
    version: str
    listeners: tuple[str, ...]
    proxy_cidrs: tuple[str, ...]
    nat_udp: int
    nat_tcp: int
    public_ips: tuple[str, ...]
    network_name: str
    feature_flags: tuple[str, ...] = ()
    interface_ipv4s: tuple[str, ...] = ()
    interface_ipv6s: tuple[str, ...] = ()
    ip_list_public_ipv6: str | None = None
    public_ipv6_addr: str | None = None
    ipv6_public_addr_prefix: str | None = None
    ip_list_public_ipv4: str | None = None
    ip_list_listeners: tuple[str, ...] = ()
    stun_last_update_time: int = 0
    stun_min_port: int = 0
    stun_max_port: int = 0


@dataclass(frozen=True)
class PeerConnection:
    """One connection of a peer as reported by ListPeer."""

    conn_id: str
    my_peer_id: int
    peer_id: int
    features: tuple[str, ...]
    tunnel: str
    tunnel_local_addr: str
    tunnel_remote_addr: str
    tunnel_resolved_remote_addr: str
    rx_bytes: int
    tx_bytes: int
    rx_packets: int
    tx_packets: int
    latency_ms: float | None
    loss_rate: float | None
    is_client: bool
    is_closed: bool
    secure_auth_level: int | None
    peer_identity_type: int | None
    network_name: str = ""
    rx_rate_bytes_per_second: float | None = None
    tx_rate_bytes_per_second: float | None = None


@dataclass(frozen=True)
class PeerInfo:
    """A peer's best connection as reported by ListPeer."""

    peer_id: int
    conn_id: str
    tunnel: str
    latency_ms: float | None
    loss_rate: float | None
    rx_bytes: int
    tx_bytes: int
    direct: bool
    is_client: bool
    rx_packets: int = 0
    tx_packets: int = 0
    tunnel_local_addr: str = ""
    tunnel_remote_addr: str = ""
    tunnel_resolved_remote_addr: str = ""
    conn_count: int = 0
    secure_auth_level: int | None = None
    peer_identity_type: int | None = None
    features: tuple[str, ...] = ()
    is_closed: bool = False
    connections: tuple[PeerConnection, ...] = ()
    default_conn_id: str = ""
    direct_conn_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class RouteInfo:
    """Route entry as reported by ListRoute."""

    peer_id: int
    hostname: str
    next_hop_peer_id: int
    cost: int
    path_latency_ms: int
    ipv4: str | None = None
    ipv6: str | None = None
    inst_id: str = ""
    version: str = ""
    nat_udp: int = 0
    nat_tcp: int = 0
    public_ips: tuple[str, ...] = ()
    proxy_cidrs: tuple[str, ...] = ()
    feature_flags: tuple[str, ...] = ()
    next_hop_peer_id_latency_first: int | None = None
    cost_latency_first: int | None = None
    path_latency_ms_latency_first: int | None = None
    public_ipv6: str | None = None
    ipv6_public_addr_prefix: str | None = None
    stun_last_update_time: int = 0
    stun_min_port: int = 0
    stun_max_port: int = 0


@dataclass(frozen=True)
class NetworkInstanceMeta:
    """Network instance metadata from ListNetworkInstanceMeta."""

    inst_id: str
    network_name: str
    config_permission: int
    instance_name: str
    source: int


@dataclass(frozen=True)
class ConnectorInfo:
    """Connector entry from ListConnector."""

    url: str
    status: int


@dataclass(frozen=True)
class PublicIpv6Lease:
    """One public IPv6 lease from ListPublicIpv6Info."""

    peer_id: int
    inst_id: str
    leased_addr: str | None
    valid_until_unix_seconds: int
    reused: bool


@dataclass(frozen=True)
class PublicIpv6Info:
    """Public IPv6 provider info from ListPublicIpv6Info."""

    provider_prefix: str | None
    leases: tuple[PublicIpv6Lease, ...] = ()


@dataclass(frozen=True)
class ForeignNetworkEntry:
    """Local foreign-network entry.

    ``network_secret_digest`` and ``trusted_keys`` are intentionally not stored.
    """

    network_name: str
    my_peer_id: int
    peers: tuple[PeerInfo, ...] = ()


@dataclass(frozen=True)
class ForeignNetworkInfo:
    """One foreign network advertised by a peer."""

    network_name: str
    peer_ids: tuple[int, ...]
    last_updated: str
    version: int


@dataclass(frozen=True)
class GlobalForeignNetworkInfo:
    """Global foreign networks advertised by one peer."""

    peer_id: int
    networks: tuple[ForeignNetworkInfo, ...] = ()


@dataclass(frozen=True)
class ForeignNetworkSummaryEntry:
    """Foreign network summary for one peer."""

    peer_id: int
    network_count: int
    peer_count: int


@dataclass(frozen=True)
class VpnPortalInfo:
    """VPN portal metadata.

    The raw client config returned by EasyTier contains private keys and is
    intentionally never stored.
    """

    vpn_type: str
    connected_clients: tuple[str, ...] = ()


@dataclass(frozen=True)
class TcpProxyEntry:
    """One active TCP proxy connection."""

    transport: str
    transport_type: int
    src: str
    dst: str
    start_time: int
    state: int


@dataclass(frozen=True)
class AclRuleStats:
    """One ACL rule with its traffic counters."""

    name: str
    description: str
    priority: int
    enabled: bool
    protocol: int
    ports: tuple[str, ...]
    source_ips: tuple[str, ...]
    destination_ips: tuple[str, ...]
    source_ports: tuple[str, ...]
    action: int
    rate_limit: int
    burst_limit: int
    stateful: bool
    source_groups: tuple[str, ...]
    destination_groups: tuple[str, ...]
    packet_count: int
    byte_count: int


@dataclass(frozen=True)
class AclConnTrackEntry:
    """One ACL connection-tracking entry."""

    src_addr: str
    dst_addr: str
    protocol: int
    state: int
    created_at: int
    last_seen: int
    packet_count: int
    byte_count: int


@dataclass(frozen=True)
class AclStats:
    """ACL statistics from GetAclStats."""

    rules: tuple[AclRuleStats, ...] = ()
    conn_track: tuple[AclConnTrackEntry, ...] = ()
    global_stats: tuple[tuple[str, int], ...] = ()


@dataclass(frozen=True)
class AclWhitelist:
    """ACL whitelist ports from GetWhitelist."""

    tcp_ports: tuple[str, ...] = ()
    udp_ports: tuple[str, ...] = ()


@dataclass(frozen=True)
class PortForwardInfo:
    """Port forward entry from ListPortForward."""

    bind_addr: str
    dst_addr: str
    socket_type: int


@dataclass(frozen=True)
class MetricSnapshot:
    """One stats metric from GetStats."""

    name: str
    value: int
    labels: tuple[tuple[str, str], ...] = ()
    rate_per_second: float | None = None


# common.PeerFeatureFlag field numbers (common.proto)
_FEATURE_FLAG_NAMES: dict[int, str] = {
    1: "is_public_server",
    2: "avoid_relay_data",
    3: "kcp_input",
    4: "no_relay_kcp",
    5: "support_conn_list_sync",
    6: "quic_input",
    7: "no_relay_quic",
    8: "is_credential_peer",
    9: "need_p2p",
    10: "disable_p2p",
    11: "ipv6_public_addr_provider",
}


# ---------------------------------------------------------------------------
# message parsers
# ---------------------------------------------------------------------------


def _parse_url(raw) -> str:
    if not isinstance(raw, bytes):
        return ""
    return _as_str(_first(_parse_fields(raw), 1))


def _parse_tunnel(raw) -> tuple[str, str, str, str]:
    """Parse common.TunnelInfo -> (tunnel_type, local, remote, resolved)."""
    if not isinstance(raw, bytes):
        return "", "", "", ""
    fields = _parse_fields(raw)
    return (
        _as_str(_first(fields, 1)),
        _parse_url(_first(fields, 2)),
        _parse_url(_first(fields, 3)),
        _parse_url(_first(fields, 4)),
    )


def _parse_stun(raw) -> tuple[int, int, tuple[str, ...], int, int, int]:
    """Parse common.StunInfo.

    Returns (udp_nat, tcp_nat, public_ips, last_update_time, min_port, max_port).
    """
    if not isinstance(raw, bytes):
        return 0, 0, (), 0, 0, 0
    fields = _parse_fields(raw)
    return (
        _as_int(_first(fields, 1), 0),
        _as_int(_first(fields, 2), 0),
        tuple(_as_str(value) for value in _all(fields, 4)),
        _as_int(_first(fields, 3), 0),
        _as_int(_first(fields, 5), 0),
        _as_int(_first(fields, 6), 0),
    )


def _parse_feature_flags(raw) -> tuple[str, ...]:
    if not isinstance(raw, bytes):
        return ()
    fields = _parse_fields(raw)
    return tuple(
        name
        for number, name in _FEATURE_FLAG_NAMES.items()
        if _as_int(_first(fields, number), 0)
    )


def _parse_ipv4_addr(raw) -> str | None:
    """Parse common.Ipv4Addr -> "a.b.c.d"."""
    if not isinstance(raw, bytes):
        return None
    addr = _as_int(_first(_parse_fields(raw), 1), 0)
    if not addr:
        return None
    return str(ipaddress.IPv4Address(addr))


def _parse_ipv6_addr(raw) -> str | None:
    """Parse common.Ipv6Addr -> canonical IPv6 string."""
    if not isinstance(raw, bytes):
        return None
    fields = _parse_fields(raw)
    parts = [_as_int(_first(fields, index), 0) for index in (1, 2, 3, 4)]
    if not any(parts):
        return None
    value = (parts[0] << 96) | (parts[1] << 64) | (parts[2] << 32) | parts[3]
    return str(ipaddress.IPv6Address(value))


def _parse_ipv4_inet(raw) -> str | None:
    """Parse common.Ipv4Inet -> "a.b.c.d/len"."""
    if not isinstance(raw, bytes):
        return None
    fields = _parse_fields(raw)
    addr = _parse_ipv4_addr(_first(fields, 1))
    if addr is None:
        return None
    prefix = _as_int(_first(fields, 2), 0)
    return f"{addr}/{prefix}" if prefix else addr


def _parse_ipv6_inet(raw) -> str | None:
    """Parse common.Ipv6Inet -> "addr/len"."""
    if not isinstance(raw, bytes):
        return None
    fields = _parse_fields(raw)
    addr = _parse_ipv6_addr(_first(fields, 1))
    if addr is None:
        return None
    prefix = _as_int(_first(fields, 2), 0)
    return f"{addr}/{prefix}" if prefix else addr


def _parse_ip_list(
    raw,
) -> tuple[str | None, tuple[str, ...], tuple[str, ...], str | None, tuple[str, ...]]:
    """Parse peer_rpc.GetIpListResponse.

    Returns (public IPv4, interface IPv4s, interface IPv6s, public IPv6,
    listeners).
    """
    if not isinstance(raw, bytes):
        return None, (), (), None, ()
    fields = _parse_fields(raw)
    public_ipv4 = _parse_ipv4_addr(_first(fields, 1))
    interface_ipv4s = tuple(
        addr for value in _all(fields, 2) if (addr := _parse_ipv4_addr(value))
    )
    interface_ipv6s = tuple(
        addr for value in _all(fields, 4) if (addr := _parse_ipv6_addr(value))
    )
    public_ipv6 = _parse_ipv6_addr(_first(fields, 3))
    listeners = tuple(url for value in _all(fields, 5) if (url := _parse_url(value)))
    return public_ipv4, interface_ipv4s, interface_ipv6s, public_ipv6, listeners


def _parse_socket_addr(raw) -> str:
    """Parse common.SocketAddr -> "ip:port" / "[ipv6]:port".

    Wildcard addresses (0.0.0.0 and ::) are preserved for bind/listen entries.
    """
    if not isinstance(raw, bytes):
        return ""
    fields = _parse_fields(raw)
    port = _as_int(_first(fields, 3), 0)
    raw_ipv4 = _first(fields, 1)
    if isinstance(raw_ipv4, bytes):
        ipv4_fields = _parse_fields(raw_ipv4)
        ipv4 = str(ipaddress.IPv4Address(_as_int(_first(ipv4_fields, 1), 0)))
        return f"{ipv4}:{port}" if port else ipv4
    raw_ipv6 = _first(fields, 2)
    if isinstance(raw_ipv6, bytes):
        ipv6_fields = _parse_fields(raw_ipv6)
        parts = [_as_int(_first(ipv6_fields, index), 0) for index in (1, 2, 3, 4)]
        value = (parts[0] << 96) | (parts[1] << 64) | (parts[2] << 32) | parts[3]
        ipv6 = str(ipaddress.IPv6Address(value))
        return f"[{ipv6}]:{port}" if port else ipv6
    return f":{port}" if port else ""


def _parse_packed_varints(data: bytes) -> list[int]:
    values: list[int] = []
    pos = 0
    length = len(data)
    while pos < length:
        value = 0
        shift = 0
        while True:
            if pos >= length:
                raise EasyTierProtocolError("truncated packed varint")
            byte = data[pos]
            pos += 1
            value |= (byte & 0x7F) << shift
            shift += 7
            if not byte & 0x80:
                break
        values.append(value)
    return values


def _parse_uint_list(fields: list[tuple[int, int | bytes]], number: int) -> list[int]:
    """Decode repeated uint32 fields that may use packed encoding."""
    values: list[int] = []
    for raw in _all(fields, number):
        if isinstance(raw, int):
            values.append(raw)
        elif isinstance(raw, bytes):
            values.extend(_parse_packed_varints(raw))
    return values


def parse_node_info(raw: bytes) -> NodeInfo:
    fields = _parse_fields(raw)

    (
        nat_udp,
        nat_tcp,
        public_ips,
        stun_last_update_time,
        stun_min_port,
        stun_max_port,
    ) = _parse_stun(_first(fields, 5))
    (
        ip_list_public_ipv4,
        interface_ipv4s,
        interface_ipv6s,
        ip_list_public_ipv6,
        ip_list_listeners,
    ) = _parse_ip_list(_first(fields, 11))

    config = _as_str(_first(fields, 8))
    network_name = ""
    if config:
        try:
            network_identity = tomllib.loads(config).get("network_identity") or {}
            network_name = str(network_identity.get("network_name") or "")
        except (tomllib.TOMLDecodeError, AttributeError):
            network_name = ""

    return NodeInfo(
        peer_id=_as_int(_first(fields, 1)),
        hostname=_as_str(_first(fields, 4)),
        ipv4=_as_str(_first(fields, 2)),
        inst_id=_as_str(_first(fields, 6)),
        version=_as_str(_first(fields, 9)),
        listeners=tuple(_as_str(value) for value in _all(fields, 7)),
        proxy_cidrs=tuple(_as_str(value) for value in _all(fields, 3)),
        nat_udp=nat_udp,
        nat_tcp=nat_tcp,
        public_ips=public_ips,
        network_name=network_name,
        feature_flags=_parse_feature_flags(_first(fields, 10)),
        interface_ipv4s=interface_ipv4s,
        interface_ipv6s=interface_ipv6s,
        ip_list_public_ipv6=ip_list_public_ipv6,
        public_ipv6_addr=_parse_ipv6_inet(_first(fields, 12)),
        ipv6_public_addr_prefix=_parse_ipv6_inet(_first(fields, 13)),
        ip_list_public_ipv4=ip_list_public_ipv4,
        ip_list_listeners=ip_list_listeners,
        stun_last_update_time=stun_last_update_time,
        stun_min_port=stun_min_port,
        stun_max_port=stun_max_port,
    )


def _parse_peer_connection(raw: bytes) -> PeerConnection:
    fields = _parse_fields(raw)
    (
        tunnel,
        tunnel_local_addr,
        tunnel_remote_addr,
        tunnel_resolved_remote_addr,
    ) = _parse_tunnel(_first(fields, 5))

    rx_bytes = 0
    tx_bytes = 0
    rx_packets = 0
    tx_packets = 0
    latency_ms: float | None = None
    stats_raw = _first(fields, 6)
    if isinstance(stats_raw, bytes):
        stats = _parse_fields(stats_raw)
        rx_bytes = _as_int(_first(stats, 1), 0)
        tx_bytes = _as_int(_first(stats, 2), 0)
        rx_packets = _as_int(_first(stats, 3), 0)
        tx_packets = _as_int(_first(stats, 4), 0)
        latency_us = _as_int(_first(stats, 5), 0)
        latency_ms = round(latency_us / 1000, 3) if latency_us else None

    loss_raw = _first(fields, 7)
    if isinstance(loss_raw, bytes) and len(loss_raw) == 4:
        loss_rate = _as_float(loss_raw, 0.0)
    else:
        loss_rate = 0.0

    auth_raw = _first(fields, 13)
    identity_raw = _first(fields, 14)

    return PeerConnection(
        conn_id=_as_str(_first(fields, 1)),
        my_peer_id=_as_int(_first(fields, 2)),
        peer_id=_as_int(_first(fields, 3)),
        features=tuple(_as_str(value) for value in _all(fields, 4)),
        tunnel=tunnel,
        tunnel_local_addr=tunnel_local_addr,
        tunnel_remote_addr=tunnel_remote_addr,
        tunnel_resolved_remote_addr=tunnel_resolved_remote_addr,
        rx_bytes=rx_bytes,
        tx_bytes=tx_bytes,
        rx_packets=rx_packets,
        tx_packets=tx_packets,
        latency_ms=latency_ms,
        loss_rate=loss_rate,
        is_client=bool(_as_int(_first(fields, 8), 0)),
        is_closed=bool(_as_int(_first(fields, 10), 0)),
        secure_auth_level=auth_raw if isinstance(auth_raw, int) else None,
        peer_identity_type=identity_raw if isinstance(identity_raw, int) else None,
        network_name=_as_str(_first(fields, 9)),
    )


def parse_peer_info(raw: bytes) -> PeerInfo:
    fields = _parse_fields(raw)
    peer_id = _as_int(_first(fields, 1))
    connections = tuple(
        _parse_peer_connection(value)
        for value in _all(fields, 2)
        if isinstance(value, bytes)
    )

    default_conn_raw = _first(fields, 3)
    default_conn = (
        uuid_to_str(default_conn_raw) if isinstance(default_conn_raw, bytes) else ""
    )
    direct_conn_ids = tuple(
        uuid_to_str(value) for value in _all(fields, 4) if isinstance(value, bytes)
    )

    chosen: PeerConnection | None = None
    if default_conn:
        for conn in connections:
            if conn.conn_id == default_conn:
                chosen = conn
                break
    if chosen is None and connections:
        positive = [
            conn
            for conn in connections
            if conn.latency_ms is not None and conn.latency_ms > 0
        ]
        chosen = (
            min(positive, key=lambda conn: conn.latency_ms or 0.0)
            if positive
            else connections[0]
        )

    return PeerInfo(
        peer_id=peer_id,
        conn_id=chosen.conn_id if chosen else "",
        tunnel=chosen.tunnel if chosen else "",
        latency_ms=chosen.latency_ms if chosen else None,
        loss_rate=chosen.loss_rate if chosen else None,
        rx_bytes=chosen.rx_bytes if chosen else 0,
        tx_bytes=chosen.tx_bytes if chosen else 0,
        direct=bool(direct_conn_ids),
        is_client=chosen.is_client if chosen else False,
        rx_packets=chosen.rx_packets if chosen else 0,
        tx_packets=chosen.tx_packets if chosen else 0,
        tunnel_local_addr=chosen.tunnel_local_addr if chosen else "",
        tunnel_remote_addr=chosen.tunnel_remote_addr if chosen else "",
        tunnel_resolved_remote_addr=(
            chosen.tunnel_resolved_remote_addr if chosen else ""
        ),
        conn_count=len(connections),
        secure_auth_level=chosen.secure_auth_level if chosen else None,
        peer_identity_type=chosen.peer_identity_type if chosen else None,
        features=chosen.features if chosen else (),
        is_closed=chosen.is_closed if chosen else False,
        connections=connections,
        default_conn_id=default_conn,
        direct_conn_ids=direct_conn_ids,
    )


def parse_route_info(raw: bytes) -> RouteInfo:
    fields = _parse_fields(raw)
    (
        nat_udp,
        nat_tcp,
        public_ips,
        stun_last_update_time,
        stun_min_port,
        stun_max_port,
    ) = _parse_stun(_first(fields, 7))
    return RouteInfo(
        peer_id=_as_int(_first(fields, 1)),
        hostname=_as_str(_first(fields, 6)),
        next_hop_peer_id=_as_int(_first(fields, 3)),
        cost=_as_int(_first(fields, 4)),
        path_latency_ms=_as_int(_first(fields, 11)),
        ipv4=_parse_ipv4_inet(_first(fields, 2)),
        ipv6=_parse_ipv6_inet(_first(fields, 15)),
        inst_id=_as_str(_first(fields, 8)),
        version=_as_str(_first(fields, 9)),
        nat_udp=nat_udp,
        nat_tcp=nat_tcp,
        public_ips=public_ips,
        proxy_cidrs=tuple(_as_str(value) for value in _all(fields, 5)),
        feature_flags=_parse_feature_flags(_first(fields, 10)),
        next_hop_peer_id_latency_first=_optional_int(fields, 12),
        cost_latency_first=_optional_int(fields, 13),
        path_latency_ms_latency_first=_optional_int(fields, 14),
        public_ipv6=_parse_ipv6_inet(_first(fields, 16)),
        ipv6_public_addr_prefix=_parse_ipv6_inet(_first(fields, 17)),
        stun_last_update_time=stun_last_update_time,
        stun_min_port=stun_min_port,
        stun_max_port=stun_max_port,
    )


def parse_public_ipv6_info(raw: bytes) -> PublicIpv6Info:
    fields = _parse_fields(raw)
    leases = []
    for value in _all(fields, 2):
        if not isinstance(value, bytes):
            continue
        lease_fields = _parse_fields(value)
        leases.append(
            PublicIpv6Lease(
                peer_id=_as_int(_first(lease_fields, 1)),
                inst_id=_as_str(_first(lease_fields, 2)),
                leased_addr=_parse_ipv6_inet(_first(lease_fields, 3)),
                valid_until_unix_seconds=_as_int(_first(lease_fields, 4)),
                reused=bool(_as_int(_first(lease_fields, 5), 0)),
            )
        )
    return PublicIpv6Info(
        provider_prefix=_parse_ipv6_inet(_first(fields, 1)),
        leases=tuple(leases),
    )


def parse_foreign_networks(raw: bytes) -> tuple[ForeignNetworkEntry, ...]:
    """Parse ListForeignNetworkResponse without storing secret digests/keys."""
    entries: list[ForeignNetworkEntry] = []
    for map_entry in _all(_parse_fields(raw), 1):
        if not isinstance(map_entry, bytes):
            continue
        map_fields = _parse_fields(map_entry)
        network_name = _as_str(_first(map_fields, 1))
        value = _first(map_fields, 2)
        if not isinstance(value, bytes):
            continue
        value_fields = _parse_fields(value)
        peers = tuple(
            parse_peer_info(peer)
            for peer in _all(value_fields, 1)
            if isinstance(peer, bytes)
        )
        entries.append(
            ForeignNetworkEntry(
                network_name=network_name,
                my_peer_id=_as_int(_first(value_fields, 3)),
                peers=peers,
            )
        )
    return tuple(entries)


def parse_global_foreign_networks(raw: bytes) -> tuple[GlobalForeignNetworkInfo, ...]:
    entries: list[GlobalForeignNetworkInfo] = []
    for map_entry in _all(_parse_fields(raw), 1):
        if not isinstance(map_entry, bytes):
            continue
        map_fields = _parse_fields(map_entry)
        peer_id = _as_int(_first(map_fields, 1))
        value = _first(map_fields, 2)
        networks: list[ForeignNetworkInfo] = []
        if isinstance(value, bytes):
            for item in _all(_parse_fields(value), 1):
                if not isinstance(item, bytes):
                    continue
                item_fields = _parse_fields(item)
                networks.append(
                    ForeignNetworkInfo(
                        network_name=_as_str(_first(item_fields, 1)),
                        peer_ids=tuple(_parse_uint_list(item_fields, 2)),
                        last_updated=_as_str(_first(item_fields, 3)),
                        version=_as_int(_first(item_fields, 4)),
                    )
                )
        entries.append(
            GlobalForeignNetworkInfo(peer_id=peer_id, networks=tuple(networks))
        )
    return tuple(entries)


def parse_foreign_network_summary(raw: bytes) -> tuple[ForeignNetworkSummaryEntry, ...]:
    fields = _parse_fields(raw)
    summary_raw = _first(fields, 1)
    if not isinstance(summary_raw, bytes):
        return ()
    entries: list[ForeignNetworkSummaryEntry] = []
    for map_entry in _all(_parse_fields(summary_raw), 1):
        if not isinstance(map_entry, bytes):
            continue
        map_fields = _parse_fields(map_entry)
        peer_id = _as_int(_first(map_fields, 1))
        value = _first(map_fields, 2)
        if isinstance(value, bytes):
            info_fields = _parse_fields(value)
            entries.append(
                ForeignNetworkSummaryEntry(
                    peer_id=_as_int(_first(info_fields, 1), peer_id),
                    network_count=_as_int(_first(info_fields, 2)),
                    peer_count=_as_int(_first(info_fields, 3)),
                )
            )
        else:
            entries.append(
                ForeignNetworkSummaryEntry(
                    peer_id=peer_id, network_count=0, peer_count=0
                )
            )
    return tuple(entries)


def parse_vpn_portal_info(raw: bytes) -> VpnPortalInfo | None:
    """Parse GetVpnPortalInfoResponse, deliberately dropping client_config."""
    fields = _parse_fields(raw)
    info_raw = _first(fields, 1)
    if not isinstance(info_raw, bytes):
        return None
    info_fields = _parse_fields(info_raw)
    return VpnPortalInfo(
        vpn_type=_as_str(_first(info_fields, 1)),
        connected_clients=tuple(_as_str(value) for value in _all(info_fields, 3)),
    )


def parse_tcp_proxy_entry(raw: bytes, transport: str) -> TcpProxyEntry:
    fields = _parse_fields(raw)
    return TcpProxyEntry(
        transport=transport,
        transport_type=_as_int(_first(fields, 5), 0),
        src=_parse_socket_addr(_first(fields, 1)),
        dst=_parse_socket_addr(_first(fields, 2)),
        start_time=_as_int(_first(fields, 3)),
        state=_as_int(_first(fields, 4), 0),
    )


def _parse_acl_rule_stats(raw: bytes) -> AclRuleStats:
    fields = _parse_fields(raw)
    rule_raw = _first(fields, 1)
    rule_fields = _parse_fields(rule_raw) if isinstance(rule_raw, bytes) else []
    stat_raw = _first(fields, 2)
    stat_fields = _parse_fields(stat_raw) if isinstance(stat_raw, bytes) else []
    return AclRuleStats(
        name=_as_str(_first(rule_fields, 1)),
        description=_as_str(_first(rule_fields, 2)),
        priority=_as_int(_first(rule_fields, 3), 0),
        enabled=bool(_as_int(_first(rule_fields, 4), 0)),
        protocol=_as_int(_first(rule_fields, 5), 0),
        ports=tuple(_as_str(value) for value in _all(rule_fields, 6)),
        source_ips=tuple(_as_str(value) for value in _all(rule_fields, 7)),
        destination_ips=tuple(_as_str(value) for value in _all(rule_fields, 8)),
        source_ports=tuple(_as_str(value) for value in _all(rule_fields, 9)),
        action=_as_int(_first(rule_fields, 10), 0),
        rate_limit=_as_int(_first(rule_fields, 11), 0),
        burst_limit=_as_int(_first(rule_fields, 12), 0),
        stateful=bool(_as_int(_first(rule_fields, 13), 0)),
        source_groups=tuple(_as_str(value) for value in _all(rule_fields, 14)),
        destination_groups=tuple(_as_str(value) for value in _all(rule_fields, 15)),
        packet_count=_as_int(_first(stat_fields, 1), 0),
        byte_count=_as_int(_first(stat_fields, 2), 0),
    )


def _parse_acl_conn_track(raw: bytes) -> AclConnTrackEntry:
    fields = _parse_fields(raw)
    return AclConnTrackEntry(
        src_addr=_parse_socket_addr(_first(fields, 1)),
        dst_addr=_parse_socket_addr(_first(fields, 2)),
        protocol=_as_int(_first(fields, 3), 0),
        state=_as_int(_first(fields, 4), 0),
        created_at=_as_int(_first(fields, 5), 0),
        last_seen=_as_int(_first(fields, 6), 0),
        packet_count=_as_int(_first(fields, 7), 0),
        byte_count=_as_int(_first(fields, 8), 0),
    )


def parse_acl_stats(raw: bytes) -> AclStats | None:
    fields = _parse_fields(raw)
    stats_raw = _first(fields, 1)
    if not isinstance(stats_raw, bytes):
        return None
    stats_fields = _parse_fields(stats_raw)
    global_stats: list[tuple[str, int]] = []
    for map_entry in _all(stats_fields, 3):
        if not isinstance(map_entry, bytes):
            continue
        map_fields = _parse_fields(map_entry)
        global_stats.append(
            (
                _as_str(_first(map_fields, 1)),
                _as_int(_first(map_fields, 2), 0),
            )
        )
    return AclStats(
        rules=tuple(
            _parse_acl_rule_stats(value)
            for value in _all(stats_fields, 1)
            if isinstance(value, bytes)
        ),
        conn_track=tuple(
            _parse_acl_conn_track(value)
            for value in _all(stats_fields, 2)
            if isinstance(value, bytes)
        ),
        global_stats=tuple(global_stats),
    )


def parse_acl_whitelist(raw: bytes) -> AclWhitelist:
    fields = _parse_fields(raw)
    return AclWhitelist(
        tcp_ports=tuple(_as_str(value) for value in _all(fields, 1)),
        udp_ports=tuple(_as_str(value) for value in _all(fields, 2)),
    )


def parse_port_forward(raw: bytes) -> PortForwardInfo:
    fields = _parse_fields(raw)
    return PortForwardInfo(
        bind_addr=_parse_socket_addr(_first(fields, 1)),
        dst_addr=_parse_socket_addr(_first(fields, 2)),
        socket_type=_as_int(_first(fields, 3), 0),
    )


def parse_mapped_listener(raw: bytes) -> str:
    fields = _parse_fields(raw)
    return _parse_url(_first(fields, 1))


def parse_metric_snapshot(raw: bytes) -> MetricSnapshot:
    fields = _parse_fields(raw)
    labels: list[tuple[str, str]] = []
    for map_entry in _all(fields, 3):
        if not isinstance(map_entry, bytes):
            continue
        map_fields = _parse_fields(map_entry)
        labels.append(
            (
                _as_str(_first(map_fields, 1)),
                _as_str(_first(map_fields, 2)),
            )
        )
    return MetricSnapshot(
        name=_as_str(_first(fields, 1)),
        value=_as_int(_first(fields, 2), 0),
        labels=tuple(sorted(labels)),
    )


def parse_network_instance_meta(raw: bytes) -> NetworkInstanceMeta:
    fields = _parse_fields(raw)
    inst_raw = _first(fields, 1)
    return NetworkInstanceMeta(
        inst_id=uuid_to_str(inst_raw) if isinstance(inst_raw, bytes) else "",
        network_name=_as_str(_first(fields, 2)),
        config_permission=_as_int(_first(fields, 3), 0),
        instance_name=_as_str(_first(fields, 4)),
        source=_as_int(_first(fields, 5), 0),
    )


def parse_connector_info(raw: bytes) -> ConnectorInfo:
    fields = _parse_fields(raw)
    return ConnectorInfo(
        url=_parse_url(_first(fields, 1)),
        status=_as_int(_first(fields, 2), 0),
    )


# ---------------------------------------------------------------------------
# client
# ---------------------------------------------------------------------------


class EasyTierSession:
    """One TCP connection to the RPC portal."""

    def __init__(
        self,
        reader: asyncio.StreamReader,
        writer: asyncio.StreamWriter,
        timeout: float,
    ) -> None:
        self._reader = reader
        self._writer = writer
        self._timeout = timeout
        self._transaction_id = 0

    async def _call(
        self,
        proto_name: str,
        method_index: int,
        request: bytes,
        *,
        domain: str = "",
    ) -> bytes:
        self._transaction_id += 1
        transaction_id = self._transaction_id

        rpc_request = _bytes(2, request) + _uint(3, _RPC_TIMEOUT_MS)
        descriptor = (
            (_string(1, domain) if domain else b"")
            + _string(2, proto_name)
            + _string(3, proto_name)
            + _uint(4, method_index)
        )
        packet = (
            _uint(1, 1)  # from_peer
            + _uint(2, 1)  # to_peer
            + _uint(3, transaction_id)
            + _bytes(4, descriptor)
            + _bytes(5, rpc_request)
            + _uint(6, 1)  # is_request
            + _uint(7, 1)  # total_pieces
            + _bytes(10, _uint(1, 1) + _uint(2, 1))  # compression_info (None/None)
        )
        header = _HEADER.pack(1, 1, _PACKET_TYPE_REQUEST, 0, 1, 0, len(packet))
        frame = struct.pack("<I", 16 + len(packet)) + header + packet

        try:
            self._writer.write(frame)
            await asyncio.wait_for(self._writer.drain(), self._timeout)

            pending_total: int | None = None
            pending_pieces: dict[int, bytes] = {}

            while True:
                length_raw = await asyncio.wait_for(
                    self._reader.readexactly(4), self._timeout
                )
                (frame_length,) = struct.unpack("<I", length_raw)
                if frame_length < 16 or frame_length > _MAX_FRAME:
                    raise EasyTierProtocolError(
                        f"unexpected frame length {frame_length}"
                    )
                frame_data = await asyncio.wait_for(
                    self._reader.readexactly(frame_length), self._timeout
                )
                packet_type = frame_data[8]
                if packet_type != _PACKET_TYPE_RESPONSE:
                    continue
                packet_fields = _parse_fields(frame_data[16:])
                if _as_int(_first(packet_fields, 3), -1) != transaction_id:
                    continue

                compression_raw = _first(packet_fields, 10)
                if isinstance(compression_raw, bytes):
                    compression_algo = _as_int(
                        _first(_parse_fields(compression_raw), 1),
                        _COMPRESSION_ALGO_INVALID,
                    )
                    if compression_algo not in (
                        _COMPRESSION_ALGO_INVALID,
                        _COMPRESSION_ALGO_NONE,
                    ):
                        raise EasyTierProtocolError(
                            f"unsupported RPC compression algorithm {compression_algo}"
                        )

                body_raw = _first(packet_fields, 5)
                if not isinstance(body_raw, bytes):
                    raise EasyTierProtocolError("response without body")

                # Large responses are sent as several body pieces.  Reassemble
                # them by piece index before decoding the RpcResponse.
                total_pieces = _as_int(_first(packet_fields, 7), 0)
                piece_idx = _as_int(_first(packet_fields, 8), 0)
                if total_pieces <= 1 and piece_idx == 0:
                    response_body = body_raw
                else:
                    if total_pieces <= 1 or total_pieces > _MAX_RPC_PIECES:
                        raise EasyTierProtocolError(
                            f"invalid response piece count {total_pieces}"
                        )
                    if piece_idx >= total_pieces:
                        raise EasyTierProtocolError(
                            f"invalid response piece index {piece_idx}/{total_pieces}"
                        )
                    if pending_total is not None and pending_total != total_pieces:
                        raise EasyTierProtocolError(
                            f"inconsistent response piece count {pending_total}/{total_pieces}"
                        )
                    pending_total = total_pieces
                    pending_pieces[piece_idx] = body_raw
                    if len(pending_pieces) < total_pieces:
                        continue
                    if sum(map(len, pending_pieces.values())) > _MAX_FRAME:
                        raise EasyTierProtocolError("reassembled response too large")
                    response_body = b"".join(
                        pending_pieces[index] for index in range(total_pieces)
                    )

                response_fields = _parse_fields(response_body)
                error = _as_str(_first(response_fields, 2))
                if error:
                    raise EasyTierError(f"RPC error: {error}")
                response_bytes = _first(response_fields, 1)
                if not isinstance(response_bytes, bytes):
                    # Proto3 omits empty bytes fields; an empty response is valid
                    # for list RPCs that currently have no entries.
                    return b""
                return response_bytes
        except TimeoutError as err:
            raise EasyTierConnectionError(
                f"timeout talking to {proto_name}/{method_index}"
            ) from err
        except (asyncio.IncompleteReadError, ConnectionError, OSError) as err:
            raise EasyTierConnectionError(f"connection error: {err}") from err

    async def list_instances(self) -> list[bytes]:
        response = await self._call("WebClientService", 5, b"")
        return [
            value
            for value in _all(_parse_fields(response), 1)
            if isinstance(value, bytes)
        ]

    async def show_node_info(self, instance: bytes) -> NodeInfo:
        request = _bytes(1, _bytes(1, instance))
        response = await self._call("PeerManageRpc", 7, request)
        raw = _first(_parse_fields(response), 1)
        if not isinstance(raw, bytes):
            raise EasyTierProtocolError("ShowNodeInfo returned no node_info")
        return parse_node_info(raw)

    async def list_peers(self, instance: bytes) -> list[PeerInfo]:
        request = _bytes(1, _bytes(1, instance))
        response = await self._call("PeerManageRpc", 1, request)
        return [
            parse_peer_info(value)
            for value in _all(_parse_fields(response), 1)
            if isinstance(value, bytes)
        ]

    async def list_routes(self, instance: bytes) -> list[RouteInfo]:
        request = _bytes(1, _bytes(1, instance))
        response = await self._call("PeerManageRpc", 3, request)
        return [
            parse_route_info(value)
            for value in _all(_parse_fields(response), 1)
            if isinstance(value, bytes)
        ]

    async def list_instance_meta(self, instance: bytes) -> NetworkInstanceMeta | None:
        response = await self._call("WebClientService", 8, _bytes(1, instance))
        for value in _all(_parse_fields(response), 1):
            if isinstance(value, bytes):
                return parse_network_instance_meta(value)
        return None

    async def list_connectors(self, instance: bytes) -> list[ConnectorInfo]:
        request = _bytes(1, _bytes(1, instance))
        response = await self._call("ConnectorManageRpc", 1, request)
        return [
            parse_connector_info(value)
            for value in _all(_parse_fields(response), 1)
            if isinstance(value, bytes)
        ]

    async def list_public_ipv6_info(self, instance: bytes) -> PublicIpv6Info:
        request = _bytes(1, _bytes(1, instance))
        response = await self._call("PeerManageRpc", 2, request)
        return parse_public_ipv6_info(response)

    async def list_foreign_networks(
        self, instance: bytes
    ) -> tuple[ForeignNetworkEntry, ...]:
        # include_trusted_keys is intentionally omitted so trusted keys are
        # never requested or parsed.
        request = _bytes(1, _bytes(1, instance))
        response = await self._call("PeerManageRpc", 5, request)
        return parse_foreign_networks(response)

    async def list_global_foreign_networks(
        self, instance: bytes
    ) -> tuple[GlobalForeignNetworkInfo, ...]:
        request = _bytes(1, _bytes(1, instance))
        response = await self._call("PeerManageRpc", 6, request)
        return parse_global_foreign_networks(response)

    async def get_foreign_network_summary(
        self, instance: bytes
    ) -> tuple[ForeignNetworkSummaryEntry, ...]:
        request = _bytes(1, _bytes(1, instance))
        response = await self._call("PeerManageRpc", 8, request)
        return parse_foreign_network_summary(response)

    async def list_mapped_listeners(self, instance: bytes) -> list[str]:
        request = _bytes(1, _bytes(1, instance))
        response = await self._call("MappedListenerManageRpc", 1, request)
        return [
            listener
            for value in _all(_parse_fields(response), 1)
            if isinstance(value, bytes) and (listener := parse_mapped_listener(value))
        ]

    async def get_vpn_portal_info(self, instance: bytes) -> VpnPortalInfo | None:
        request = _bytes(1, _bytes(1, instance))
        response = await self._call("VpnPortalRpc", 1, request)
        return parse_vpn_portal_info(response)

    async def list_tcp_proxy_entries(
        self, instance: bytes, domain: str
    ) -> list[TcpProxyEntry]:
        request = _bytes(1, _bytes(1, instance))
        response = await self._call("TcpProxyRpc", 1, request, domain=domain)
        return [
            parse_tcp_proxy_entry(value, domain)
            for value in _all(_parse_fields(response), 1)
            if isinstance(value, bytes)
        ]

    async def get_acl_stats(self, instance: bytes) -> AclStats | None:
        request = _bytes(1, _bytes(1, instance))
        response = await self._call("AclManageRpc", 1, request)
        return parse_acl_stats(response)

    async def get_acl_whitelist(self, instance: bytes) -> AclWhitelist:
        request = _bytes(1, _bytes(1, instance))
        response = await self._call("AclManageRpc", 2, request)
        return parse_acl_whitelist(response)

    async def list_port_forwards(self, instance: bytes) -> list[PortForwardInfo]:
        request = _bytes(1, _bytes(1, instance))
        response = await self._call("PortForwardManageRpc", 1, request)
        return [
            parse_port_forward(value)
            for value in _all(_parse_fields(response), 1)
            if isinstance(value, bytes)
        ]

    async def get_stats(self, instance: bytes) -> list[MetricSnapshot]:
        request = _bytes(1, _bytes(1, instance))
        response = await self._call("StatsRpc", 1, request)
        return [
            parse_metric_snapshot(value)
            for value in _all(_parse_fields(response), 1)
            if isinstance(value, bytes)
        ]


class EasyTierClient:
    """Connection factory for an EasyTier node's RPC portal."""

    def __init__(
        self,
        host: str,
        port: int = 15888,
        timeout: float = 5.0,
    ) -> None:
        self.host = host
        self.port = port
        self.timeout = timeout

    @asynccontextmanager
    async def session(self) -> AsyncIterator[EasyTierSession]:
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(self.host, self.port), self.timeout
            )
        except TimeoutError as err:
            raise EasyTierConnectionError(
                f"timeout connecting to {self.host}:{self.port}"
            ) from err
        except OSError as err:
            raise EasyTierConnectionError(
                f"cannot connect to {self.host}:{self.port}: {err}"
            ) from err
        try:
            yield EasyTierSession(reader, writer, self.timeout)
        finally:
            writer.close()
            try:
                await writer.wait_closed()
            except (TimeoutError, OSError):
                pass
