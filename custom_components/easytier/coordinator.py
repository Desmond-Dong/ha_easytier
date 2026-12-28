"""Data update coordinator for the EasyTier integration."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import (
    ConnectorInfo,
    EasyTierClient,
    EasyTierError,
    EasyTierProtocolError,
    NetworkInstanceMeta,
    NodeInfo,
    PeerConnection,
    PeerInfo,
    RouteInfo,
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


@dataclass(frozen=True)
class EasyTierData:
    """Coordinator data snapshot."""

    node: NodeInfo
    peers: dict[int, PeerData]
    routes: dict[int, RouteInfo]
    meta: NetworkInstanceMeta | None = None
    connectors: tuple[ConnectorInfo, ...] = ()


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
                except (EasyTierError, asyncio.TimeoutError) as err:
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
                except (EasyTierError, asyncio.TimeoutError) as err:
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
                except (EasyTierError, asyncio.TimeoutError) as err:
                    _LOGGER.debug(
                        "failed to read connectors from %s:%s: %s",
                        self.client.host,
                        self.client.port,
                        err,
                    )
        except (EasyTierError, asyncio.TimeoutError) as err:
            # Rediscover the network instance after a failure; an EasyTier
            # restart can assign a new instance UUID.
            self._instance = None
            raise UpdateFailed(
                f"cannot read EasyTier node {self.client.host}:{self.client.port}: {err}"
            ) from err

        return self._build_data(node, peers, routes, meta, connectors)

    @staticmethod
    def _build_data(
        node: NodeInfo,
        peers: list[PeerInfo],
        routes: list[RouteInfo],
        meta: NetworkInstanceMeta | None = None,
        connectors: tuple[ConnectorInfo, ...] = (),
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
        )
