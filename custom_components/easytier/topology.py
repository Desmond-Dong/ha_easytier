"""Read-only topology data and sidebar panel registration."""

from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import HomeAssistantView, StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import (
    ACL_ACTIONS,
    ACL_CONN_STATES,
    ACL_PROTOCOLS,
    CONFIG_PERMISSION_NO_DELETE,
    CONFIG_PERMISSION_READ_ONLY,
    CONFIG_SOURCES,
    CONNECTOR_STATUSES,
    DOMAIN,
    NAT_TYPES,
    SOCKET_TYPES,
    TCP_PROXY_STATES,
    TCP_PROXY_TRANSPORTS,
)
from .coordinator import EasyTierCoordinator, EasyTierData, PeerData

_LOGGER = logging.getLogger(__name__)

PANEL_URL_PATH = "easytier-topology"
PANEL_WEBCOMPONENT = "easytier-topology-panel"
PANEL_STATIC_PATH = "/easytier/frontend"
PANEL_MODULE_FILE = "easytier-topology-panel.js"
PANEL_MODULE_URL = f"{PANEL_STATIC_PATH}/{PANEL_MODULE_FILE}"
TOPOLOGY_API_URL = "/api/easytier/topology"

_DATA_VIEW_REGISTERED = "topology_view_registered"
_DATA_PANEL_REGISTERED = "topology_panel_registered"
_DATA_STATIC_REGISTERED = "topology_static_registered"
_DATA_LOADED_ENTRIES = "topology_loaded_entries"


def _config_permission_label(permission: int) -> str:
    if permission & CONFIG_PERMISSION_READ_ONLY:
        return "read_only"
    if permission & CONFIG_PERMISSION_NO_DELETE:
        return "no_delete"
    return "read_write"


def _serialize_node(data: EasyTierData) -> dict[str, Any]:
    """Serialize node information without config or network secrets."""
    node = data.node
    meta = data.meta
    return {
        "peer_id": node.peer_id,
        "hostname": node.hostname,
        "version": node.version,
        "network_name": node.network_name,
        "inst_id": node.inst_id,
        "virtual_ipv4": node.ipv4,
        "interface_ipv4s": list(node.interface_ipv4s),
        "interface_ipv6s": list(node.interface_ipv6s),
        "public_ips": list(node.public_ips),
        "virtual_ipv6": node.public_ipv6_addr,
        "virtual_ipv6_prefix": node.ipv6_public_addr_prefix,
        "ip_list_public_ipv4": node.ip_list_public_ipv4,
        "ip_list_public_ipv6": node.ip_list_public_ipv6,
        "ip_list_listeners": list(node.ip_list_listeners),
        "stun_last_update_time": node.stun_last_update_time,
        "stun_min_port": node.stun_min_port,
        "stun_max_port": node.stun_max_port,
        "nat_udp": node.nat_udp,
        "nat_tcp": node.nat_tcp,
        "nat_udp_label": NAT_TYPES.get(node.nat_udp, "unknown"),
        "nat_tcp_label": NAT_TYPES.get(node.nat_tcp, "unknown"),
        "listeners": list(node.listeners),
        "proxy_cidrs": list(node.proxy_cidrs),
        "feature_flags": list(node.feature_flags),
        "instance_name": meta.instance_name if meta is not None else None,
        "config_permission": meta.config_permission if meta is not None else None,
        "config_permission_label": (
            _config_permission_label(meta.config_permission)
            if meta is not None
            else None
        ),
        "instance_source": meta.source if meta is not None else None,
        "instance_source_label": (
            CONFIG_SOURCES.get(meta.source, str(meta.source))
            if meta is not None
            else None
        ),
    }


def _serialize_peer(peer: PeerData) -> dict[str, Any]:
    """Serialize a peer and its route/connection details."""
    return {
        "peer_id": peer.peer_id,
        "hostname": peer.hostname,
        "latency_ms": peer.latency_ms,
        "path_latency_ms": peer.path_latency_ms,
        "loss_rate": peer.loss_rate,
        "rx_bytes": peer.rx_bytes,
        "tx_bytes": peer.tx_bytes,
        "rx_rate_bytes_per_second": peer.rx_rate_bytes_per_second,
        "tx_rate_bytes_per_second": peer.tx_rate_bytes_per_second,
        "rx_packets": peer.rx_packets,
        "tx_packets": peer.tx_packets,
        "tunnel": peer.tunnel,
        "direct": peer.direct,
        "is_client": peer.is_client,
        "cost": peer.cost,
        "next_hop_peer_id": peer.next_hop_peer_id,
        "next_hop_hostname": peer.next_hop_hostname,
        "conn_id": peer.conn_id,
        "conn_count": peer.conn_count,
        "virtual_ipv4": peer.virtual_ipv4,
        "virtual_ipv6": peer.virtual_ipv6,
        "virtual_ipv6_prefix": peer.ipv6_public_addr_prefix,
        "inst_id": peer.inst_id,
        "version": peer.version,
        "nat_udp": peer.nat_udp,
        "nat_tcp": peer.nat_tcp,
        "nat_udp_label": NAT_TYPES.get(peer.nat_udp, "unknown"),
        "nat_tcp_label": NAT_TYPES.get(peer.nat_tcp, "unknown"),
        "public_ips": list(peer.public_ips),
        "public_ipv6": peer.public_ipv6,
        "proxy_cidrs": list(peer.proxy_cidrs),
        "features": list(peer.features),
        "feature_flags": list(peer.feature_flags),
        "secure_auth_level": peer.secure_auth_level,
        "peer_identity_type": peer.peer_identity_type,
        "default_conn_id": peer.default_conn_id,
        "direct_conn_ids": list(peer.direct_conn_ids),
        "is_closed": peer.is_closed,
        "latency_first_next_hop_peer_id": peer.latency_first_next_hop_peer_id,
        "latency_first_next_hop_hostname": peer.latency_first_next_hop_hostname,
        "latency_first_cost": peer.latency_first_cost,
        "latency_first_path_latency_ms": peer.latency_first_path_latency_ms,
        "connections": [
            {
                "conn_id": conn.conn_id,
                "local_peer_id": conn.my_peer_id,
                "network_name": conn.network_name,
                "tunnel": conn.tunnel,
                "local_addr": conn.tunnel_local_addr,
                "remote_addr": conn.tunnel_remote_addr,
                "resolved_remote_addr": conn.tunnel_resolved_remote_addr,
                "latency_ms": conn.latency_ms,
                "loss_rate": conn.loss_rate,
                "rx_bytes": conn.rx_bytes,
                "tx_bytes": conn.tx_bytes,
                "rx_rate_bytes_per_second": conn.rx_rate_bytes_per_second,
                "tx_rate_bytes_per_second": conn.tx_rate_bytes_per_second,
                "rx_packets": conn.rx_packets,
                "tx_packets": conn.tx_packets,
                "is_client": conn.is_client,
                "is_closed": conn.is_closed,
                "features": list(conn.features),
                "secure_auth_level": conn.secure_auth_level,
                "peer_identity_type": conn.peer_identity_type,
            }
            for conn in peer.connections
        ],
    }


def _serialize_routes(data: EasyTierData) -> list[dict[str, Any]]:
    """Serialize every route in the local node's route table."""
    routes: list[dict[str, Any]] = []
    for route in data.routes.values():
        next_hop_peer_id = route.next_hop_peer_id or None
        next_hop_hostname: str | None = None
        if next_hop_peer_id is not None:
            if next_hop_peer_id == route.peer_id:
                next_hop_hostname = route.hostname
            else:
                hop = data.routes.get(next_hop_peer_id)
                next_hop_hostname = (
                    hop.hostname
                    if hop is not None and hop.hostname
                    else f"Peer {next_hop_peer_id}"
                )
        routes.append(
            {
                "peer_id": route.peer_id,
                "hostname": route.hostname,
                "next_hop_peer_id": next_hop_peer_id,
                "next_hop_hostname": next_hop_hostname,
                "cost": route.cost,
                "path_latency_ms": route.path_latency_ms,
                "virtual_ipv4": route.ipv4,
                "virtual_ipv6": route.ipv6,
                "version": route.version,
                "inst_id": route.inst_id,
                "nat_udp": route.nat_udp,
                "nat_tcp": route.nat_tcp,
                "nat_udp_label": NAT_TYPES.get(route.nat_udp, "unknown"),
                "nat_tcp_label": NAT_TYPES.get(route.nat_tcp, "unknown"),
                "public_ips": list(route.public_ips),
                "proxy_cidrs": list(route.proxy_cidrs),
                "feature_flags": list(route.feature_flags),
                "latency_first_next_hop_peer_id": (
                    route.next_hop_peer_id_latency_first
                ),
                "latency_first_cost": route.cost_latency_first,
                "latency_first_path_latency_ms": route.path_latency_ms_latency_first,
                "public_ipv6": route.public_ipv6,
                "ipv6_public_addr_prefix": route.ipv6_public_addr_prefix,
                "stun_last_update_time": route.stun_last_update_time,
                "stun_min_port": route.stun_min_port,
                "stun_max_port": route.stun_max_port,
            }
        )
    return routes


def _serialize_connectors(data: EasyTierData) -> list[dict[str, Any]]:
    """Serialize EasyTier connectors."""
    return [
        {
            "url": connector.url,
            "status": connector.status,
            "status_label": CONNECTOR_STATUSES.get(
                connector.status, str(connector.status)
            ),
            "connected": connector.status == 0,
        }
        for connector in data.connectors
    ]


def _peer_hostname(data: EasyTierData, peer_id: int) -> str | None:
    """Resolve a peer's hostname when it is part of the local peer table."""
    peer = data.peers.get(peer_id)
    return peer.hostname if peer is not None and peer.hostname else None


def _serialize_stats(data: EasyTierData) -> list[dict[str, Any]]:
    """Serialize every statistics metric snapshot with its labels and rate."""
    return [
        {
            "name": metric.name,
            "value": metric.value,
            "labels": {key: value for key, value in metric.labels},
            "rate_per_second": metric.rate_per_second,
        }
        for metric in data.stats
    ]


def _serialize_public_ipv6(data: EasyTierData) -> dict[str, Any] | None:
    """Serialize public IPv6 provider prefix and leases."""
    info = data.public_ipv6
    if info is None:
        return None
    return {
        "provider_prefix": info.provider_prefix,
        "leases": [
            {
                "peer_id": lease.peer_id,
                "peer_hostname": _peer_hostname(data, lease.peer_id),
                "inst_id": lease.inst_id,
                "leased_addr": lease.leased_addr,
                "valid_until_unix_seconds": lease.valid_until_unix_seconds,
                "reused": lease.reused,
            }
            for lease in info.leases
        ],
    }


def _serialize_foreign_networks(data: EasyTierData) -> dict[str, Any]:
    """Serialize local, global and summary foreign-network information."""
    local = []
    for entry in data.foreign_networks:
        local.append(
            {
                "network_name": entry.network_name,
                "my_peer_id": entry.my_peer_id,
                "peers": [
                    {
                        "peer_id": peer.peer_id,
                        "hostname": _peer_hostname(data, peer.peer_id),
                        "conn_id": peer.conn_id,
                        "tunnel": peer.tunnel,
                        "direct": peer.direct,
                        "is_client": peer.is_client,
                        "is_closed": peer.is_closed,
                        "latency_ms": peer.latency_ms,
                        "loss_rate": peer.loss_rate,
                        "rx_bytes": peer.rx_bytes,
                        "tx_bytes": peer.tx_bytes,
                        "rx_packets": peer.rx_packets,
                        "tx_packets": peer.tx_packets,
                        "conn_count": peer.conn_count,
                    }
                    for peer in entry.peers
                ],
            }
        )
    global_networks = [
        {
            "peer_id": entry.peer_id,
            "peer_hostname": _peer_hostname(data, entry.peer_id),
            "networks": [
                {
                    "network_name": network.network_name,
                    "peer_ids": list(network.peer_ids),
                    "last_updated": network.last_updated,
                    "version": network.version,
                }
                for network in entry.networks
            ],
        }
        for entry in data.global_foreign_networks
    ]
    summary = [
        {
            "peer_id": entry.peer_id,
            "peer_hostname": _peer_hostname(data, entry.peer_id),
            "network_count": entry.network_count,
            "peer_count": entry.peer_count,
        }
        for entry in data.foreign_network_summary
    ]
    return {"local": local, "global": global_networks, "summary": summary}


def _serialize_vpn_portal(data: EasyTierData) -> dict[str, Any] | None:
    """Serialize VPN portal metadata (never the client config/private key)."""
    portal = data.vpn_portal
    if portal is None:
        return None
    return {
        "vpn_type": portal.vpn_type,
        "connected_clients": list(portal.connected_clients),
    }


def _serialize_tcp_proxy_entries(data: EasyTierData) -> list[dict[str, Any]]:
    """Serialize active TCP proxy connections."""
    return [
        {
            "transport": entry.transport,
            "transport_type": entry.transport_type,
            "transport_label": TCP_PROXY_TRANSPORTS.get(
                entry.transport_type, str(entry.transport_type)
            ),
            "src": entry.src,
            "dst": entry.dst,
            "start_time": entry.start_time,
            "state": entry.state,
            "state_label": TCP_PROXY_STATES.get(entry.state, str(entry.state)),
        }
        for entry in data.tcp_proxy_entries
    ]


def _serialize_acl(data: EasyTierData) -> dict[str, Any]:
    """Serialize ACL statistics and whitelist ports."""
    acl_stats = data.acl_stats
    whitelist = data.acl_whitelist
    stats_payload: dict[str, Any] | None = None
    if acl_stats is not None:
        stats_payload = {
            "rules": [
                {
                    "name": rule.name,
                    "description": rule.description,
                    "priority": rule.priority,
                    "enabled": rule.enabled,
                    "protocol": rule.protocol,
                    "protocol_label": ACL_PROTOCOLS.get(
                        rule.protocol, str(rule.protocol)
                    ),
                    "ports": list(rule.ports),
                    "source_ips": list(rule.source_ips),
                    "destination_ips": list(rule.destination_ips),
                    "source_ports": list(rule.source_ports),
                    "action": rule.action,
                    "action_label": ACL_ACTIONS.get(rule.action, str(rule.action)),
                    "rate_limit": rule.rate_limit,
                    "burst_limit": rule.burst_limit,
                    "stateful": rule.stateful,
                    "source_groups": list(rule.source_groups),
                    "destination_groups": list(rule.destination_groups),
                    "packet_count": rule.packet_count,
                    "byte_count": rule.byte_count,
                }
                for rule in acl_stats.rules
            ],
            "conn_track": [
                {
                    "src_addr": entry.src_addr,
                    "dst_addr": entry.dst_addr,
                    "protocol": entry.protocol,
                    "protocol_label": ACL_PROTOCOLS.get(
                        entry.protocol, str(entry.protocol)
                    ),
                    "state": entry.state,
                    "state_label": ACL_CONN_STATES.get(entry.state, str(entry.state)),
                    "created_at": entry.created_at,
                    "last_seen": entry.last_seen,
                    "packet_count": entry.packet_count,
                    "byte_count": entry.byte_count,
                }
                for entry in acl_stats.conn_track
            ],
            "global": [
                {"key": key, "value": value} for key, value in acl_stats.global_stats
            ],
        }
    whitelist_payload = (
        {
            "tcp_ports": list(whitelist.tcp_ports),
            "udp_ports": list(whitelist.udp_ports),
        }
        if whitelist is not None
        else None
    )
    return {"stats": stats_payload, "whitelist": whitelist_payload}


def _serialize_port_forwards(data: EasyTierData) -> list[dict[str, Any]]:
    """Serialize configured port forwards."""
    return [
        {
            "bind_addr": entry.bind_addr,
            "dst_addr": entry.dst_addr,
            "socket_type": entry.socket_type,
            "socket_type_label": SOCKET_TYPES.get(
                entry.socket_type, str(entry.socket_type)
            ),
        }
        for entry in data.port_forwards
    ]


def _serialize_entry(
    entry: ConfigEntry, coordinator: EasyTierCoordinator
) -> dict[str, Any]:
    """Serialize one configured EasyTier node."""
    data = coordinator.data
    payload: dict[str, Any] = {
        "entry_id": entry.entry_id,
        "title": entry.title,
        "available": bool(
            data is not None and getattr(coordinator, "last_update_success", False)
        ),
        "node": None,
        "peers": [],
        "routes": [],
        "connectors": [],
        "stats": [],
        "public_ipv6": None,
        "foreign_networks": {"local": [], "global": [], "summary": []},
        "mapped_listeners": [],
        "vpn_portal": None,
        "acl": {"stats": None, "whitelist": None},
        "port_forwards": [],
        "tcp_proxy_entries": [],
    }
    if data is None:
        return payload

    payload["node"] = _serialize_node(data)
    payload["peers"] = [_serialize_peer(peer) for peer in data.peers.values()]
    payload["routes"] = _serialize_routes(data)
    payload["connectors"] = _serialize_connectors(data)
    payload["stats"] = _serialize_stats(data)
    payload["public_ipv6"] = _serialize_public_ipv6(data)
    payload["foreign_networks"] = _serialize_foreign_networks(data)
    payload["mapped_listeners"] = list(data.mapped_listeners)
    payload["vpn_portal"] = _serialize_vpn_portal(data)
    payload["acl"] = _serialize_acl(data)
    payload["port_forwards"] = _serialize_port_forwards(data)
    payload["tcp_proxy_entries"] = _serialize_tcp_proxy_entries(data)
    return payload


def build_topology_payload(hass: HomeAssistant) -> dict[str, Any]:
    """Build the read-only topology payload for the frontend panel."""
    entries: list[dict[str, Any]] = []
    for entry in hass.config_entries.async_entries(DOMAIN):
        coordinator = getattr(entry, "runtime_data", None)
        if coordinator is None:
            continue
        entries.append(_serialize_entry(entry, coordinator))
    return {
        "entries": entries,
        "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
    }


class EasyTierTopologyView(HomeAssistantView):
    """Authenticated API endpoint serving the current topology."""

    url = TOPOLOGY_API_URL
    name = "api:easytier:topology"
    requires_auth = True

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass

    async def get(self, request: Any) -> Any:
        """Return current topology data."""
        return self.json(build_topology_payload(self.hass))


async def _async_get_version(hass: HomeAssistant) -> str:
    """Read the integration version for panel module cache busting."""
    manifest_path = Path(__file__).parent / "manifest.json"
    try:
        content = await hass.async_add_executor_job(manifest_path.read_text, "utf-8")
        return str(json.loads(content).get("version") or "")
    except (OSError, json.JSONDecodeError, TypeError, ValueError):
        return ""


async def async_register_topology_panel(hass: HomeAssistant) -> None:
    """Register the authenticated API view, static assets, and sidebar panel."""
    data = hass.data.setdefault(DOMAIN, {})
    if not data.get(_DATA_VIEW_REGISTERED):
        hass.http.register_view(EasyTierTopologyView(hass))
        data[_DATA_VIEW_REGISTERED] = True

    if data.get(_DATA_PANEL_REGISTERED):
        return

    frontend_dir = Path(__file__).parent / "frontend"
    module_path = frontend_dir / PANEL_MODULE_FILE
    if not await hass.async_add_executor_job(module_path.exists):
        _LOGGER.warning("EasyTier topology panel module not found at %s", module_path)
        return

    if not data.get(_DATA_STATIC_REGISTERED):
        try:
            await hass.http.async_register_static_paths(
                [
                    StaticPathConfig(
                        PANEL_STATIC_PATH, str(frontend_dir), cache_headers=False
                    )
                ]
            )
        except RuntimeError:
            _LOGGER.debug("EasyTier topology static path is already registered")
        except Exception as err:  # noqa: BLE001 - optional UI must not block setup
            _LOGGER.warning(
                "Unable to register EasyTier topology frontend assets: %s", err
            )
            return
        data[_DATA_STATIC_REGISTERED] = True

    version = await _async_get_version(hass)
    module_url = f"{PANEL_MODULE_URL}?v={version}" if version else PANEL_MODULE_URL

    try:
        await panel_custom.async_register_panel(
            hass,
            webcomponent_name=PANEL_WEBCOMPONENT,
            frontend_url_path=PANEL_URL_PATH,
            sidebar_title="EasyTier 拓扑",
            sidebar_icon="mdi:lan-connect",
            module_url=module_url,
            embed_iframe=False,
            require_admin=False,
        )
    except Exception as err:  # noqa: BLE001 - optional UI must not block setup
        _LOGGER.warning("Unable to register EasyTier topology panel: %s", err)
        return

    data[_DATA_PANEL_REGISTERED] = True


def async_unregister_topology_panel(hass: HomeAssistant) -> None:
    """Remove the sidebar panel when no EasyTier entry remains loaded."""
    data = hass.data.get(DOMAIN)
    if not isinstance(data, dict) or not data.get(_DATA_PANEL_REGISTERED):
        return
    frontend.async_remove_panel(hass, PANEL_URL_PATH)
    data[_DATA_PANEL_REGISTERED] = False


def async_add_loaded_entry(
    hass: HomeAssistant, entry_id: str, *, show_panel: bool = True
) -> None:
    """Track a loaded config entry for panel lifecycle handling."""
    data = hass.data.setdefault(DOMAIN, {})
    loaded = data.get(_DATA_LOADED_ENTRIES)
    if isinstance(loaded, set):
        loaded = {loaded_id: True for loaded_id in loaded}
        data[_DATA_LOADED_ENTRIES] = loaded
    elif not isinstance(loaded, dict):
        loaded = {}
        data[_DATA_LOADED_ENTRIES] = loaded
    loaded[entry_id] = bool(show_panel)


def async_remove_loaded_entry(hass: HomeAssistant, entry_id: str) -> None:
    """Untrack a loaded entry and remove the panel if no entry shows it."""
    data = hass.data.get(DOMAIN)
    if not isinstance(data, dict):
        return
    loaded = data.get(_DATA_LOADED_ENTRIES)
    if isinstance(loaded, dict):
        loaded.pop(entry_id, None)
        if not any(loaded.values()):
            async_unregister_topology_panel(hass)
    elif isinstance(loaded, set):
        loaded.discard(entry_id)
        if not loaded:
            async_unregister_topology_panel(hass)
