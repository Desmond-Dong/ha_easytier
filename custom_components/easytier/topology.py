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

from .const import CONNECTOR_STATUSES, DOMAIN, NAT_TYPES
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


def _serialize_node(data: EasyTierData) -> dict[str, Any]:
    """Serialize node information without config or network secrets."""
    node = data.node
    return {
        "peer_id": node.peer_id,
        "hostname": node.hostname,
        "version": node.version,
        "virtual_ipv4": node.ipv4,
        "interface_ipv4s": list(node.interface_ipv4s),
        "interface_ipv6s": list(node.interface_ipv6s),
        "public_ips": list(node.public_ips),
        "nat_udp": node.nat_udp,
        "nat_tcp": node.nat_tcp,
        "nat_udp_label": NAT_TYPES.get(node.nat_udp, "unknown"),
        "nat_tcp_label": NAT_TYPES.get(node.nat_tcp, "unknown"),
        "listeners": list(node.listeners),
        "proxy_cidrs": list(node.proxy_cidrs),
        "feature_flags": list(node.feature_flags),
        "instance_name": data.meta.instance_name if data.meta is not None else None,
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
        "version": peer.version,
        "nat_udp": peer.nat_udp,
        "nat_tcp": peer.nat_tcp,
        "nat_udp_label": NAT_TYPES.get(peer.nat_udp, "unknown"),
        "nat_tcp_label": NAT_TYPES.get(peer.nat_tcp, "unknown"),
        "public_ips": list(peer.public_ips),
        "proxy_cidrs": list(peer.proxy_cidrs),
        "features": list(peer.features),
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
                "tunnel": conn.tunnel,
                "local_addr": conn.tunnel_local_addr,
                "remote_addr": conn.tunnel_remote_addr,
                "resolved_remote_addr": conn.tunnel_resolved_remote_addr,
                "latency_ms": conn.latency_ms,
                "loss_rate": conn.loss_rate,
                "rx_bytes": conn.rx_bytes,
                "tx_bytes": conn.tx_bytes,
                "rx_packets": conn.rx_packets,
                "tx_packets": conn.tx_packets,
                "is_client": conn.is_client,
                "is_closed": conn.is_closed,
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
    }
    if data is None:
        return payload

    payload["node"] = _serialize_node(data)
    payload["peers"] = [_serialize_peer(peer) for peer in data.peers.values()]
    payload["routes"] = _serialize_routes(data)
    payload["connectors"] = _serialize_connectors(data)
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
