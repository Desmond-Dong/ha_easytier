"""Data update coordinator for the EasyTier integration."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, replace
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import (
    TCP_PROXY_DOMAINS,
    AclStats,
    AclWhitelist,
    ConnectorInfo,
    EasyTierClient,
    EasyTierConnectionError,
    EasyTierError,
    EasyTierProtocolError,
    ForeignNetworkEntry,
    ForeignNetworkSummaryEntry,
    GlobalForeignNetworkInfo,
    MetricSnapshot,
    NetworkInstanceMeta,
    NodeInfo,
    PeerConnection,
    PeerInfo,
    PortForwardInfo,
    PublicIpv6Info,
    RouteInfo,
    TcpProxyEntry,
    VpnPortalInfo,
)
from .const import DOMAIN, SCAN_INTERVAL_SECONDS

_LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class PeerData:
    """Peer information merged from ListPeer and ListRoute."""

    peer_id: int
    hostname: str
    latency_ms: float | None
    loss_rate: float | None
    rx_bytes: int
    tx_bytes: int
    tunnel: str
    direct: bool
    is_client: bool
    cost: int | None
    next_hop_peer_id: int | None
    next_hop_hostname: str | None = None
    path_latency_ms: int | None = None
    conn_id: str = ""
    conn_count: int = 0
    rx_packets: int = 0
    tx_packets: int = 0
    tunnel_local_addr: str = ""
    tunnel_remote_addr: str = ""
    tunnel_resolved_remote_addr: str = ""
    secure_auth_level: int | None = None
    peer_identity_type: int | None = None
    virtual_ipv4: str | None = None
    virtual_ipv6: str | None = None
    version: str = ""
    inst_id: str = ""
    nat_udp: int = 0
    nat_tcp: int = 0
    public_ips: tuple[str, ...] = ()
    proxy_cidrs: tuple[str, ...] = ()
    feature_flags: tuple[str, ...] = ()
    connections: tuple[PeerConnection, ...] = ()
    default_conn_id: str = ""
    direct_conn_ids: tuple[str, ...] = ()
    features: tuple[str, ...] = ()
    is_closed: bool = False
    latency_first_next_hop_peer_id: int | None = None
    latency_first_next_hop_hostname: str | None = None
    latency_first_cost: int | None = None
    latency_first_path_latency_ms: int | None = None
    public_ipv6: str | None = None
    ipv6_public_addr_prefix: str | None = None
    rx_rate_bytes_per_second: float | None = None
    tx_rate_bytes_per_second: float | None = None


@dataclass(frozen=True)
class EasyTierData:
    """Coordinator data snapshot."""

    node: NodeInfo
    peers: dict[int, PeerData]
    routes: dict[int, RouteInfo]
    meta: NetworkInstanceMeta | None = None
    connectors: tuple[ConnectorInfo, ...] = ()
    stats: tuple[MetricSnapshot, ...] = ()
    public_ipv6: PublicIpv6Info | None = None
    foreign_networks: tuple[ForeignNetworkEntry, ...] = ()
    global_foreign_networks: tuple[GlobalForeignNetworkInfo, ...] = ()
    foreign_network_summary: tuple[ForeignNetworkSummaryEntry, ...] = ()
    mapped_listeners: tuple[str, ...] = ()
    vpn_portal: VpnPortalInfo | None = None
    tcp_proxy_entries: tuple[TcpProxyEntry, ...] = ()
    acl_stats: AclStats | None = None
    acl_whitelist: AclWhitelist | None = None
    port_forwards: tuple[PortForwardInfo, ...] = ()


def _counter_rate(previous: int | None, current: int, elapsed: float) -> float | None:
    """Compute a per-second rate, returning None on missing data or reset."""
    if previous is None or elapsed <= 0 or current < previous:
        return None
    return (current - previous) / elapsed


def _apply_traffic_rates(
    previous: EasyTierData, current: EasyTierData, elapsed: float
) -> EasyTierData:
    """Fill per-connection, per-peer and per-metric rates from the last snapshot."""
    if elapsed <= 0:
        return current

    new_peers: dict[int, PeerData] = {}
    for peer_id, peer in current.peers.items():
        previous_peer = previous.peers.get(peer_id)
        previous_conns = (
            {conn.conn_id: conn for conn in previous_peer.connections}
            if previous_peer is not None
            else {}
        )
        chosen_rx_rate: float | None = None
        chosen_tx_rate: float | None = None
        new_connections: list[PeerConnection] = []
        for conn in peer.connections:
            previous_conn = previous_conns.get(conn.conn_id) if conn.conn_id else None
            rx_rate = _counter_rate(
                previous_conn.rx_bytes if previous_conn is not None else None,
                conn.rx_bytes,
                elapsed,
            )
            tx_rate = _counter_rate(
                previous_conn.tx_bytes if previous_conn is not None else None,
                conn.tx_bytes,
                elapsed,
            )
            if previous_conn is not None:
                new_connections.append(
                    replace(
                        conn,
                        rx_rate_bytes_per_second=rx_rate,
                        tx_rate_bytes_per_second=tx_rate,
                    )
                )
            else:
                new_connections.append(conn)
            if conn.conn_id == peer.conn_id:
                chosen_rx_rate = rx_rate
                chosen_tx_rate = tx_rate
        new_peers[peer_id] = replace(
            peer,
            connections=tuple(new_connections),
            rx_rate_bytes_per_second=chosen_rx_rate,
            tx_rate_bytes_per_second=chosen_tx_rate,
        )

    previous_metrics = {
        (metric.name, metric.labels): metric.value for metric in previous.stats
    }
    new_metrics: list[MetricSnapshot] = []
    for metric in current.stats:
        previous_value = previous_metrics.get((metric.name, metric.labels))
        rate = _counter_rate(previous_value, metric.value, elapsed)
        new_metrics.append(
            replace(metric, rate_per_second=rate) if rate is not None else metric
        )

    return replace(current, peers=new_peers, stats=tuple(new_metrics))


class EasyTierCoordinator(DataUpdateCoordinator[EasyTierData]):
    """Poll a single EasyTier node (one TCP connection per refresh)."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        client: EasyTierClient,
    ) -> None:
        self.entry = entry
        self.client = client
        self._instance: bytes | None = None
        self._warned_multiple_instances = False
        self._warned_partial_failure = False
        # The EasyTier instance UUID can change when the daemon restarts. Use a
        # config-entry based identifier so the node device and its peer children
        # keep a stable identity across restarts.
        self.device_identifier = f"{entry.entry_id}_node"
        self.node_device_id: str | None = None
        self._last_data_monotonic: float | None = None

        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN} {client.host}:{client.port}",
            update_interval=timedelta(seconds=SCAN_INTERVAL_SECONDS),
        )

    async def _async_update_data(self) -> EasyTierData:
        previous = self.data

        try:
            async with self.client.session() as session:
                if self._instance is None:
                    instances = await session.list_instances()
                    if not instances:
                        raise EasyTierProtocolError(
                            "the EasyTier node reports no network instance"
                        )
                    if len(instances) > 1 and not self._warned_multiple_instances:
                        self._warned_multiple_instances = True
                        _LOGGER.warning(
                            "EasyTier node %s:%s has %d network instances; "
                            "only the first one is monitored",
                            self.client.host,
                            self.client.port,
                            len(instances),
                        )
                    self._instance = instances[0]

                node = await session.show_node_info(self._instance)

                try:
                    peers = await session.list_peers(self._instance)
                    routes = await session.list_routes(self._instance)
                except (TimeoutError, EasyTierError) as err:
                    if previous is None:
                        raise UpdateFailed(
                            f"failed to read peers/routes: {err}"
                        ) from err
                    if not self._warned_partial_failure:
                        self._warned_partial_failure = True
                        _LOGGER.warning(
                            "failed to refresh peers/routes from %s:%s (%s); "
                            "keeping previous values",
                            self.client.host,
                            self.client.port,
                            err,
                        )
                    else:
                        _LOGGER.debug(
                            "still unable to refresh peers/routes from %s:%s: %s",
                            self.client.host,
                            self.client.port,
                            err,
                        )
                    return previous
                if self._warned_partial_failure:
                    self._warned_partial_failure = False
                    _LOGGER.info(
                        "refreshing peers/routes from %s:%s recovered",
                        self.client.host,
                        self.client.port,
                    )

                meta = previous.meta if previous else None
                try:
                    new_meta = await session.list_instance_meta(self._instance)
                except (TimeoutError, EasyTierError) as err:
                    _LOGGER.debug(
                        "failed to read instance metadata from %s:%s: %s",
                        self.client.host,
                        self.client.port,
                        err,
                    )
                else:
                    if new_meta is not None:
                        meta = new_meta

                connectors = previous.connectors if previous else ()
                try:
                    connectors = tuple(await session.list_connectors(self._instance))
                except (TimeoutError, EasyTierError) as err:
                    _LOGGER.debug(
                        "failed to read connectors from %s:%s: %s",
                        self.client.host,
                        self.client.port,
                        err,
                    )

                async def read_optional(label: str, coroutine, fallback):
                    try:
                        return await coroutine
                    except (TimeoutError, EasyTierError) as err:
                        _LOGGER.debug(
                            "failed to read %s from %s:%s: %s",
                            label,
                            self.client.host,
                            self.client.port,
                            err,
                        )
                        return fallback

                stats = tuple(
                    await read_optional(
                        "statistics",
                        session.get_stats(self._instance),
                        list(previous.stats) if previous else [],
                    )
                )
                public_ipv6 = await read_optional(
                    "public IPv6 info",
                    session.list_public_ipv6_info(self._instance),
                    previous.public_ipv6 if previous else None,
                )
                foreign_networks = tuple(
                    await read_optional(
                        "foreign networks",
                        session.list_foreign_networks(self._instance),
                        list(previous.foreign_networks) if previous else [],
                    )
                )
                global_foreign_networks = tuple(
                    await read_optional(
                        "global foreign networks",
                        session.list_global_foreign_networks(self._instance),
                        list(previous.global_foreign_networks) if previous else [],
                    )
                )
                foreign_network_summary = tuple(
                    await read_optional(
                        "foreign network summary",
                        session.get_foreign_network_summary(self._instance),
                        list(previous.foreign_network_summary) if previous else [],
                    )
                )
                mapped_listeners = tuple(
                    await read_optional(
                        "mapped listeners",
                        session.list_mapped_listeners(self._instance),
                        list(previous.mapped_listeners) if previous else [],
                    )
                )
                vpn_portal = await read_optional(
                    "VPN portal",
                    session.get_vpn_portal_info(self._instance),
                    previous.vpn_portal if previous else None,
                )
                acl_stats = await read_optional(
                    "ACL statistics",
                    session.get_acl_stats(self._instance),
                    previous.acl_stats if previous else None,
                )
                acl_whitelist = await read_optional(
                    "ACL whitelist",
                    session.get_acl_whitelist(self._instance),
                    previous.acl_whitelist if previous else None,
                )
                port_forwards = tuple(
                    await read_optional(
                        "port forwards",
                        session.list_port_forwards(self._instance),
                        list(previous.port_forwards) if previous else [],
                    )
                )
                tcp_proxy_entries = previous.tcp_proxy_entries if previous else ()
                collected_tcp_entries: list[TcpProxyEntry] = []
                tcp_read_complete = True
                for domain in TCP_PROXY_DOMAINS:
                    try:
                        collected_tcp_entries.extend(
                            await session.list_tcp_proxy_entries(self._instance, domain)
                        )
                    except EasyTierConnectionError as err:
                        tcp_read_complete = False
                        _LOGGER.debug(
                            "failed to read TCP proxy entries from %s:%s: %s",
                            self.client.host,
                            self.client.port,
                            err,
                        )
                        break
                    except (TimeoutError, EasyTierError) as err:
                        # The RPC is only registered for some transports; a
                        # missing service is normal and reported as an error.
                        _LOGGER.debug(
                            "TCP proxy domain %s unavailable on %s:%s: %s",
                            domain,
                            self.client.host,
                            self.client.port,
                            err,
                        )
                if tcp_read_complete:
                    tcp_proxy_entries = tuple(collected_tcp_entries)
        except (TimeoutError, EasyTierError) as err:
            # Rediscover the network instance after a failure; an EasyTier
            # restart can assign a new instance UUID.
            self._instance = None
            raise UpdateFailed(
                f"cannot read EasyTier node {self.client.host}:{self.client.port}: {err}"
            ) from err

        now = time.monotonic()
        data = self._build_data(
            node,
            peers,
            routes,
            meta,
            connectors,
            stats=stats,
            public_ipv6=public_ipv6,
            foreign_networks=foreign_networks,
            global_foreign_networks=global_foreign_networks,
            foreign_network_summary=foreign_network_summary,
            mapped_listeners=mapped_listeners,
            vpn_portal=vpn_portal,
            tcp_proxy_entries=tcp_proxy_entries,
            acl_stats=acl_stats,
            acl_whitelist=acl_whitelist,
            port_forwards=port_forwards,
        )
        if previous is not None and self._last_data_monotonic is not None:
            data = _apply_traffic_rates(previous, data, now - self._last_data_monotonic)
        self._last_data_monotonic = now
        return data

    @staticmethod
    def _build_data(
        node: NodeInfo,
        peers: list[PeerInfo],
        routes: list[RouteInfo],
        meta: NetworkInstanceMeta | None = None,
        connectors: tuple[ConnectorInfo, ...] = (),
        *,
        stats: tuple[MetricSnapshot, ...] = (),
        public_ipv6: PublicIpv6Info | None = None,
        foreign_networks: tuple[ForeignNetworkEntry, ...] = (),
        global_foreign_networks: tuple[GlobalForeignNetworkInfo, ...] = (),
        foreign_network_summary: tuple[ForeignNetworkSummaryEntry, ...] = (),
        mapped_listeners: tuple[str, ...] = (),
        vpn_portal: VpnPortalInfo | None = None,
        tcp_proxy_entries: tuple[TcpProxyEntry, ...] = (),
        acl_stats: AclStats | None = None,
        acl_whitelist: AclWhitelist | None = None,
        port_forwards: tuple[PortForwardInfo, ...] = (),
    ) -> EasyTierData:
        route_by_peer = {route.peer_id: route for route in routes}
        peer_map: dict[int, PeerData] = {}
        for peer in peers:
            route = route_by_peer.get(peer.peer_id)
            hostname = (
                route.hostname if route and route.hostname else f"Peer {peer.peer_id}"
            )
            next_hop_peer_id = (route.next_hop_peer_id or None) if route else None
            next_hop_hostname: str | None = None
            if next_hop_peer_id:
                if next_hop_peer_id == peer.peer_id:
                    next_hop_hostname = hostname
                else:
                    next_hop_route = route_by_peer.get(next_hop_peer_id)
                    next_hop_hostname = (
                        next_hop_route.hostname
                        if next_hop_route and next_hop_route.hostname
                        else f"Peer {next_hop_peer_id}"
                    )
            latency_first_next_hop_peer_id = (
                (route.next_hop_peer_id_latency_first or None) if route else None
            )
            latency_first_next_hop_hostname: str | None = None
            if latency_first_next_hop_peer_id:
                if latency_first_next_hop_peer_id == peer.peer_id:
                    latency_first_next_hop_hostname = hostname
                else:
                    lf_route = route_by_peer.get(latency_first_next_hop_peer_id)
                    latency_first_next_hop_hostname = (
                        lf_route.hostname
                        if lf_route and lf_route.hostname
                        else f"Peer {latency_first_next_hop_peer_id}"
                    )
            peer_map[peer.peer_id] = PeerData(
                peer_id=peer.peer_id,
                hostname=hostname,
                latency_ms=peer.latency_ms,
                loss_rate=peer.loss_rate,
                rx_bytes=peer.rx_bytes,
                tx_bytes=peer.tx_bytes,
                tunnel=peer.tunnel,
                direct=peer.direct,
                is_client=peer.is_client,
                cost=route.cost if route else None,
                next_hop_peer_id=next_hop_peer_id,
                next_hop_hostname=next_hop_hostname,
                path_latency_ms=route.path_latency_ms if route else None,
                conn_id=peer.conn_id,
                conn_count=peer.conn_count,
                rx_packets=peer.rx_packets,
                tx_packets=peer.tx_packets,
                tunnel_local_addr=peer.tunnel_local_addr,
                tunnel_remote_addr=peer.tunnel_remote_addr,
                tunnel_resolved_remote_addr=peer.tunnel_resolved_remote_addr,
                secure_auth_level=peer.secure_auth_level,
                peer_identity_type=peer.peer_identity_type,
                virtual_ipv4=route.ipv4 if route else None,
                virtual_ipv6=route.ipv6 if route else None,
                version=route.version if route else "",
                inst_id=route.inst_id if route else "",
                nat_udp=route.nat_udp if route else 0,
                nat_tcp=route.nat_tcp if route else 0,
                public_ips=route.public_ips if route else (),
                proxy_cidrs=route.proxy_cidrs if route else (),
                feature_flags=route.feature_flags if route else (),
                connections=peer.connections,
                default_conn_id=peer.default_conn_id,
                direct_conn_ids=peer.direct_conn_ids,
                features=peer.features,
                is_closed=peer.is_closed,
                latency_first_next_hop_peer_id=latency_first_next_hop_peer_id,
                latency_first_next_hop_hostname=latency_first_next_hop_hostname,
                latency_first_cost=route.cost_latency_first if route else None,
                latency_first_path_latency_ms=(
                    route.path_latency_ms_latency_first if route else None
                ),
                public_ipv6=route.public_ipv6 if route else None,
                ipv6_public_addr_prefix=(
                    route.ipv6_public_addr_prefix if route else None
                ),
            )
        return EasyTierData(
            node=node,
            peers=peer_map,
            routes=route_by_peer,
            meta=meta,
            connectors=connectors,
            stats=stats,
            public_ipv6=public_ipv6,
            foreign_networks=foreign_networks,
            global_foreign_networks=global_foreign_networks,
            foreign_network_summary=foreign_network_summary,
            mapped_listeners=mapped_listeners,
            vpn_portal=vpn_portal,
            tcp_proxy_entries=tcp_proxy_entries,
            acl_stats=acl_stats,
            acl_whitelist=acl_whitelist,
            port_forwards=port_forwards,
        )
