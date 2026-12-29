"""Constants for the EasyTier integration."""

from __future__ import annotations

DOMAIN = "easytier"
NAME = "EasyTier"

CONF_HOST = "host"
CONF_PORT = "port"
CONF_SHOW_TOPOLOGY_PANEL = "show_topology_panel"

DEFAULT_PORT = 15888
DEFAULT_SHOW_TOPOLOGY_PANEL = True
# Polling interval is intentionally not user-configurable.
SCAN_INTERVAL_SECONDS = 30

MANUFACTURER = "EasyTier"
MODEL = "EasyTier Node"

# common.NatType (easytier/src/proto/common.proto)
NAT_TYPES: dict[int, str] = {
    0: "unknown",
    1: "open_internet",
    2: "no_pat",
    3: "full_cone",
    4: "restricted",
    5: "port_restricted",
    6: "symmetric",
    7: "sym_udp_firewall",
    8: "symmetric_easy_inc",
    9: "symmetric_easy_dec",
}
NAT_TYPE_OPTIONS = list(NAT_TYPES.values())

CONNECTION_OPTIONS = ["direct", "relayed"]
TUNNEL_OPTIONS = ["tcp", "udp", "ws", "wss", "quic", "kcp", "other"]
NEXT_HOP_OPTIONS = ["direct", "relayed"]

# peer_rpc.SecureAuthLevel / peer_rpc.PeerIdentityType
SECURE_AUTH_LEVELS: dict[int, str] = {
    0: "none",
    1: "encrypted_unauthenticated",
    2: "peer_verified",
    3: "network_secret_confirmed",
}
PEER_IDENTITY_TYPES: dict[int, str] = {
    0: "admin",
    1: "credential",
    2: "shared_node",
}

# api.instance.ConnectorStatus
CONNECTOR_STATUSES: dict[int, str] = {
    0: "connected",
    1: "disconnected",
    2: "connecting",
}

# api.manage.ConfigSource
CONFIG_SOURCES: dict[int, str] = {
    0: "unspecified",
    1: "user",
    2: "webhook",
}

# common.ConfigFilePermission bit flags
CONFIG_PERMISSION_READ_ONLY = 1 << 0
CONFIG_PERMISSION_NO_DELETE = 1 << 1

# acl.Protocol / acl.Action / acl.ConnState (acl.proto)
ACL_PROTOCOLS: dict[int, str] = {
    0: "unspecified",
    1: "tcp",
    2: "udp",
    3: "icmp",
    4: "icmpv6",
    5: "any",
}
ACL_ACTIONS: dict[int, str] = {
    0: "noop",
    1: "allow",
    2: "drop",
}
ACL_CONN_STATES: dict[int, str] = {
    0: "new",
    1: "established",
    2: "related",
    3: "invalid",
}

# api.instance.TcpProxyEntryState / TcpProxyEntryTransportType
TCP_PROXY_STATES: dict[int, str] = {
    0: "unknown",
    1: "syn_received",
    2: "connecting_dst",
    3: "connected",
    4: "closed",
    5: "closing_src",
    6: "closing_dst",
}
TCP_PROXY_TRANSPORTS: dict[int, str] = {
    0: "tcp",
    1: "kcp",
    2: "quic",
}

# common.SocketType
SOCKET_TYPES: dict[int, str] = {
    0: "tcp",
    1: "udp",
}
