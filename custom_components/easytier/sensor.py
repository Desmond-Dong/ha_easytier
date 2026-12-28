"""Sensor platform for the EasyTier integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    PERCENTAGE,
    EntityCategory,
    UnitOfInformation,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    CONFIG_PERMISSION_NO_DELETE,
    CONFIG_PERMISSION_READ_ONLY,
    CONFIG_SOURCES,
    CONNECTION_OPTIONS,
    CONNECTOR_STATUSES,
    NAT_TYPES,
    NAT_TYPE_OPTIONS,
    NEXT_HOP_OPTIONS,
    PEER_IDENTITY_TYPES,
    SECURE_AUTH_LEVELS,
    TUNNEL_OPTIONS,
)
from .coordinator import EasyTierData, EasyTierCoordinator, PeerData
from .entity import EasyTierEntity, EasyTierPeerEntity

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class EasyTierNodeSensorDescription(SensorEntityDescription):
    """Description of a node level sensor."""

    value_fn: Callable[[EasyTierData], Any]
    attributes_fn: Callable[[EasyTierData], dict[str, Any] | None] | None = None


@dataclass(frozen=True, kw_only=True)
class EasyTierPeerSensorDescription(SensorEntityDescription):
    """Description of a per-peer sensor."""

    value_fn: Callable[[PeerData], Any]
    attributes_fn: Callable[[PeerData], dict[str, Any] | None] | None = None


def _nat_type(data: EasyTierData) -> str:
    return NAT_TYPES.get(data.node.nat_udp, "unknown")


def _public_ip(data: EasyTierData) -> str | None:
    for address in data.node.public_ips:
        if ":" not in address:
            return address
    return data.node.public_ips[0] if data.node.public_ips else None


def _node_version_attrs(data: EasyTierData) -> dict[str, Any] | None:
    if data.node.feature_flags:
        return {"feature_flags": list(data.node.feature_flags)}
    return None


def _node_public_ip_attrs(data: EasyTierData) -> dict[str, Any] | None:
    if data.node.public_ips:
        return {"public_ips": list(data.node.public_ips)}
    return None


def _node_listeners(data: EasyTierData) -> str | None:
    return ", ".join(data.node.listeners) if data.node.listeners else None


def _node_listeners_attrs(data: EasyTierData) -> dict[str, Any] | None:
    if data.node.listeners:
        return {"listeners": list(data.node.listeners)}
    return None


def _node_proxy_cidrs(data: EasyTierData) -> str | None:
    return ", ".join(data.node.proxy_cidrs) if data.node.proxy_cidrs else None


def _node_proxy_cidrs_attrs(data: EasyTierData) -> dict[str, Any] | None:
    if data.node.proxy_cidrs:
        return {"proxy_cidrs": list(data.node.proxy_cidrs)}
    return None


def _network_name(data: EasyTierData) -> str | None:
    if data.meta and data.meta.network_name:
        return data.meta.network_name
    return data.node.network_name or None


def _config_permission(value: int) -> str:
    flags = [
        "read_only" if value & CONFIG_PERMISSION_READ_ONLY else "editable",
        "no_delete" if value & CONFIG_PERMISSION_NO_DELETE else "deletable",
    ]
    return ", ".join(flags)


def _instance_name(data: EasyTierData) -> str | None:
    if data.meta and data.meta.instance_name:
        return data.meta.instance_name
    return None


def _instance_name_attrs(data: EasyTierData) -> dict[str, Any] | None:
    if data.meta is None:
        return None
    attrs: dict[str, Any] = {
        "config_source": CONFIG_SOURCES.get(data.meta.source, str(data.meta.source)),
        "config_permission": _config_permission(data.meta.config_permission),
    }
    if data.meta.network_name:
        attrs["network_name"] = data.meta.network_name
    return attrs


def _interface_ipv4(data: EasyTierData) -> str | None:
    if data.node.interface_ipv4s:
        return ", ".join(data.node.interface_ipv4s)
    return None


def _interface_ipv4_attrs(data: EasyTierData) -> dict[str, Any] | None:
    if data.node.interface_ipv4s:
        return {"interface_ipv4s": list(data.node.interface_ipv4s)}
    return None


def _interface_ipv6(data: EasyTierData) -> str | None:
    if data.node.interface_ipv6s:
        return ", ".join(data.node.interface_ipv6s)
    return None


def _interface_ipv6_attrs(data: EasyTierData) -> dict[str, Any] | None:
    attrs: dict[str, Any] = {}
    if data.node.interface_ipv6s:
        attrs["interface_ipv6s"] = list(data.node.interface_ipv6s)
    if data.node.ip_list_public_ipv6:
        attrs["public_ipv6"] = data.node.ip_list_public_ipv6
    if data.node.public_ipv6_addr:
        attrs["public_ipv6_addr"] = data.node.public_ipv6_addr
    if data.node.ipv6_public_addr_prefix:
        attrs["ipv6_public_addr_prefix"] = data.node.ipv6_public_addr_prefix
    return attrs or None


def _connector_count_attrs(data: EasyTierData) -> dict[str, Any] | None:
    if not data.connectors:
        return None
    connectors = [
        {
            "url": connector.url,
            "status": CONNECTOR_STATUSES.get(connector.status, str(connector.status)),
        }
        for connector in data.connectors
    ]
    return {
        "connected_count": sum(
            1 for connector in data.connectors if connector.status == 0
        ),
        "connectors": connectors,
    }


def _connector_connected_count(data: EasyTierData) -> int:
    return sum(1 for connector in data.connectors if connector.status == 0)


def _connector_connected_attrs(data: EasyTierData) -> dict[str, Any] | None:
    if not data.connectors:
        return None
    return {"connector_count": len(data.connectors)}


def _direct_peer_count(data: EasyTierData) -> int:
    return sum(1 for peer in data.peers.values() if peer.direct)


def _direct_peer_attrs(data: EasyTierData) -> dict[str, Any] | None:
    peers = [peer.hostname for peer in data.peers.values() if peer.direct]
    return {"peers": peers} if peers else None


def _relayed_peer_count(data: EasyTierData) -> int:
    return sum(1 for peer in data.peers.values() if not peer.direct)


def _relayed_peer_attrs(data: EasyTierData) -> dict[str, Any] | None:
    peers = [peer.hostname for peer in data.peers.values() if not peer.direct]
    return {"peers": peers} if peers else None


def _total_connections(data: EasyTierData) -> int:
    return sum(peer.conn_count for peer in data.peers.values())


def _total_connections_attrs(data: EasyTierData) -> dict[str, Any] | None:
    if not data.peers:
        return None
    return {"by_peer": {peer.hostname: peer.conn_count for peer in data.peers.values()}}


def _total_rx(data: EasyTierData) -> int:
    return sum(peer.rx_bytes for peer in data.peers.values())


def _total_rx_attrs(data: EasyTierData) -> dict[str, Any] | None:
    if not data.peers:
        return None
    return {"by_peer": {peer.hostname: peer.rx_bytes for peer in data.peers.values()}}


def _total_tx(data: EasyTierData) -> int:
    return sum(peer.tx_bytes for peer in data.peers.values())


def _total_tx_attrs(data: EasyTierData) -> dict[str, Any] | None:
    if not data.peers:
        return None
    return {"by_peer": {peer.hostname: peer.tx_bytes for peer in data.peers.values()}}


def _total_rx_packets(data: EasyTierData) -> int:
    return sum(peer.rx_packets for peer in data.peers.values())


def _total_tx_packets(data: EasyTierData) -> int:
    return sum(peer.tx_packets for peer in data.peers.values())


def _latency_samples(data: EasyTierData) -> list[tuple[str, float]]:
    return [
        (peer.hostname, peer.latency_ms)
        for peer in data.peers.values()
        if peer.latency_ms is not None
    ]


def _avg_latency(data: EasyTierData) -> float | None:
    samples = _latency_samples(data)
    if not samples:
        return None
    return round(sum(value for _, value in samples) / len(samples), 3)


def _avg_latency_attrs(data: EasyTierData) -> dict[str, Any] | None:
    samples = _latency_samples(data)
    if not samples:
        return None
    values = [value for _, value in samples]
    return {
        "min_ms": min(values),
        "max_ms": max(values),
        "peers": dict(samples),
    }


def _path_latency_samples(data: EasyTierData) -> list[tuple[str, int]]:
    return [
        (peer.hostname, peer.path_latency_ms)
        for peer in data.peers.values()
        if peer.path_latency_ms is not None
    ]


def _avg_path_latency(data: EasyTierData) -> float | None:
    samples = _path_latency_samples(data)
    if not samples:
        return None
    return round(sum(value for _, value in samples) / len(samples), 1)


def _avg_path_latency_attrs(data: EasyTierData) -> dict[str, Any] | None:
    samples = _path_latency_samples(data)
    if not samples:
        return None
    values = [value for _, value in samples]
    return {
        "min_ms": min(values),
        "max_ms": max(values),
        "peers": dict(samples),
    }


def _peer_connection(peer: PeerData) -> str:
    return "direct" if peer.direct else "relayed"


def _peer_tunnel(peer: PeerData) -> str:
    tunnel = (peer.tunnel or "").lower()
    return tunnel if tunnel in TUNNEL_OPTIONS else "other"


def _peer_nat_type(peer: PeerData) -> str:
    return NAT_TYPES.get(peer.nat_udp, "unknown")


def _connection_to_dict(conn) -> dict[str, Any]:
    attrs: dict[str, Any] = {
        "conn_id": conn.conn_id,
        "tunnel": conn.tunnel,
        "local_addr": conn.tunnel_local_addr,
        "remote_addr": conn.tunnel_remote_addr,
        "resolved_remote_addr": conn.tunnel_resolved_remote_addr,
        "latency_ms": conn.latency_ms,
        "loss_percent": (
            round(conn.loss_rate * 100, 2) if conn.loss_rate is not None else None
        ),
        "rx_bytes": conn.rx_bytes,
        "tx_bytes": conn.tx_bytes,
        "rx_packets": conn.rx_packets,
        "tx_packets": conn.tx_packets,
        "is_client": conn.is_client,
        "is_closed": conn.is_closed,
    }
    if conn.features:
        attrs["features"] = list(conn.features)
    if conn.secure_auth_level is not None:
        attrs["secure_auth_level"] = SECURE_AUTH_LEVELS.get(
            conn.secure_auth_level, str(conn.secure_auth_level)
        )
    if conn.peer_identity_type is not None:
        attrs["peer_identity_type"] = PEER_IDENTITY_TYPES.get(
            conn.peer_identity_type, str(conn.peer_identity_type)
        )
    return attrs


def _peer_connection_attrs(peer: PeerData) -> dict[str, Any] | None:
    attrs: dict[str, Any] = {
        "conn_id": peer.conn_id,
        "connection_count": peer.conn_count,
        "is_client": peer.is_client,
        "is_closed": peer.is_closed,
    }
    if peer.default_conn_id:
        attrs["default_conn_id"] = peer.default_conn_id
    if peer.direct_conn_ids:
        attrs["direct_conn_ids"] = list(peer.direct_conn_ids)
    if peer.features:
        attrs["features"] = list(peer.features)
    if peer.secure_auth_level is not None:
        attrs["secure_auth_level"] = SECURE_AUTH_LEVELS.get(
            peer.secure_auth_level, str(peer.secure_auth_level)
        )
    if peer.peer_identity_type is not None:
        attrs["peer_identity_type"] = PEER_IDENTITY_TYPES.get(
            peer.peer_identity_type, str(peer.peer_identity_type)
        )
    if peer.connections:
        attrs["connections"] = [_connection_to_dict(conn) for conn in peer.connections]
    return attrs


def _peer_tunnel_attrs(peer: PeerData) -> dict[str, Any] | None:
    attrs: dict[str, Any] = {}
    if peer.tunnel_local_addr:
        attrs["local_addr"] = peer.tunnel_local_addr
    if peer.tunnel_remote_addr:
        attrs["remote_addr"] = peer.tunnel_remote_addr
    if peer.tunnel_resolved_remote_addr:
        attrs["resolved_remote_addr"] = peer.tunnel_resolved_remote_addr
    return attrs or None


def _peer_nat_attrs(peer: PeerData) -> dict[str, Any] | None:
    attrs: dict[str, Any] = {"tcp_nat_type": NAT_TYPES.get(peer.nat_tcp, "unknown")}
    if peer.public_ips:
        attrs["public_ips"] = list(peer.public_ips)
    return attrs


def _peer_virtual_ipv4_attrs(peer: PeerData) -> dict[str, Any] | None:
    attrs: dict[str, Any] = {}
    if peer.virtual_ipv6:
        attrs["virtual_ipv6"] = peer.virtual_ipv6
    if peer.public_ipv6:
        attrs["public_ipv6"] = peer.public_ipv6
    if peer.ipv6_public_addr_prefix:
        attrs["ipv6_public_addr_prefix"] = peer.ipv6_public_addr_prefix
    if peer.proxy_cidrs:
        attrs["proxy_cidrs"] = list(peer.proxy_cidrs)
    if peer.inst_id:
        attrs["instance_id"] = peer.inst_id
    return attrs or None


def _peer_version_attrs(peer: PeerData) -> dict[str, Any] | None:
    if peer.feature_flags:
        return {"feature_flags": list(peer.feature_flags)}
    return None


def _peer_next_hop(peer: PeerData) -> str | None:
    if peer.next_hop_peer_id is None:
        return None
    return "direct" if peer.next_hop_peer_id == peer.peer_id else "relayed"


def _peer_next_hop_attrs(peer: PeerData) -> dict[str, Any] | None:
    attrs: dict[str, Any] = {}
    if peer.next_hop_peer_id is not None:
        attrs["next_hop_peer_id"] = peer.next_hop_peer_id
        attrs["is_direct"] = peer.next_hop_peer_id == peer.peer_id
        if peer.next_hop_hostname:
            attrs["next_hop_hostname"] = peer.next_hop_hostname
    if peer.latency_first_next_hop_peer_id is not None:
        attrs["latency_first_next_hop_peer_id"] = peer.latency_first_next_hop_peer_id
        attrs["latency_first_is_direct"] = (
            peer.latency_first_next_hop_peer_id == peer.peer_id
        )
        if peer.latency_first_next_hop_hostname:
            attrs["latency_first_next_hop_hostname"] = (
                peer.latency_first_next_hop_hostname
            )
    return attrs or None


def _peer_route_cost_attrs(peer: PeerData) -> dict[str, Any] | None:
    if peer.latency_first_cost is not None:
        return {"latency_first_cost": peer.latency_first_cost}
    return None


def _peer_path_latency_attrs(peer: PeerData) -> dict[str, Any] | None:
    if peer.latency_first_path_latency_ms is not None:
        return {"latency_first_path_latency_ms": peer.latency_first_path_latency_ms}
    return None


NODE_SENSORS: tuple[EasyTierNodeSensorDescription, ...] = (
    EasyTierNodeSensorDescription(
        key="peer_count",
        translation_key="peer_count",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: len(data.peers),
    ),
    EasyTierNodeSensorDescription(
        key="route_count",
        translation_key="route_count",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: len(data.routes),
    ),
    EasyTierNodeSensorDescription(
        key="direct_peer_count",
        translation_key="direct_peer_count",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_direct_peer_count,
        attributes_fn=_direct_peer_attrs,
    ),
    EasyTierNodeSensorDescription(
        key="relayed_peer_count",
        translation_key="relayed_peer_count",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_relayed_peer_count,
        attributes_fn=_relayed_peer_attrs,
    ),
    EasyTierNodeSensorDescription(
        key="total_connections",
        translation_key="total_connections",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_total_connections,
        attributes_fn=_total_connections_attrs,
    ),
    EasyTierNodeSensorDescription(
        key="total_rx",
        translation_key="total_rx",
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.BYTES,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_total_rx,
        attributes_fn=_total_rx_attrs,
    ),
    EasyTierNodeSensorDescription(
        key="total_tx",
        translation_key="total_tx",
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.BYTES,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_total_tx,
        attributes_fn=_total_tx_attrs,
    ),
    EasyTierNodeSensorDescription(
        key="avg_latency",
        translation_key="avg_latency",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MILLISECONDS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=_avg_latency,
        attributes_fn=_avg_latency_attrs,
    ),
    EasyTierNodeSensorDescription(
        key="hostname",
        translation_key="hostname",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: data.node.hostname or None,
    ),
    EasyTierNodeSensorDescription(
        key="version",
        translation_key="version",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: data.node.version or None,
        attributes_fn=_node_version_attrs,
    ),
    EasyTierNodeSensorDescription(
        key="virtual_ipv4",
        translation_key="virtual_ipv4",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: data.node.ipv4 or None,
    ),
    EasyTierNodeSensorDescription(
        key="nat_type",
        translation_key="nat_type",
        entity_category=EntityCategory.DIAGNOSTIC,
        device_class=SensorDeviceClass.ENUM,
        options=NAT_TYPE_OPTIONS,
        value_fn=_nat_type,
        attributes_fn=lambda data: {
            "tcp_nat_type": NAT_TYPES.get(data.node.nat_tcp, "unknown")
        },
    ),
    EasyTierNodeSensorDescription(
        key="public_ip",
        translation_key="public_ip",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_public_ip,
        attributes_fn=_node_public_ip_attrs,
    ),
    EasyTierNodeSensorDescription(
        key="network_name",
        translation_key="network_name",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_network_name,
    ),
    EasyTierNodeSensorDescription(
        key="instance_name",
        translation_key="instance_name",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_instance_name,
        attributes_fn=_instance_name_attrs,
    ),
    EasyTierNodeSensorDescription(
        key="connector_count",
        translation_key="connector_count",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: len(data.connectors),
        attributes_fn=_connector_count_attrs,
    ),
    EasyTierNodeSensorDescription(
        key="connector_connected_count",
        translation_key="connector_connected_count",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_connector_connected_count,
        attributes_fn=_connector_connected_attrs,
    ),
    EasyTierNodeSensorDescription(
        key="interface_ipv4",
        translation_key="interface_ipv4",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_interface_ipv4,
        attributes_fn=_interface_ipv4_attrs,
    ),
    EasyTierNodeSensorDescription(
        key="interface_ipv6",
        translation_key="interface_ipv6",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_interface_ipv6,
        attributes_fn=_interface_ipv6_attrs,
    ),
    EasyTierNodeSensorDescription(
        key="node_id",
        translation_key="node_id",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: data.node.peer_id or None,
    ),
    EasyTierNodeSensorDescription(
        key="instance_id",
        translation_key="instance_id",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: data.node.inst_id or None,
    ),
    EasyTierNodeSensorDescription(
        key="listen_addresses",
        translation_key="listen_addresses",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_node_listeners,
        attributes_fn=_node_listeners_attrs,
    ),
    EasyTierNodeSensorDescription(
        key="proxy_cidrs",
        translation_key="proxy_cidrs",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_node_proxy_cidrs,
        attributes_fn=_node_proxy_cidrs_attrs,
    ),
    EasyTierNodeSensorDescription(
        key="total_rx_packets",
        translation_key="total_rx_packets",
        entity_category=EntityCategory.DIAGNOSTIC,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_total_rx_packets,
    ),
    EasyTierNodeSensorDescription(
        key="total_tx_packets",
        translation_key="total_tx_packets",
        entity_category=EntityCategory.DIAGNOSTIC,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_total_tx_packets,
    ),
    EasyTierNodeSensorDescription(
        key="avg_path_latency",
        translation_key="avg_path_latency",
        entity_category=EntityCategory.DIAGNOSTIC,
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MILLISECONDS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        value_fn=_avg_path_latency,
        attributes_fn=_avg_path_latency_attrs,
    ),
)

PEER_SENSORS: tuple[EasyTierPeerSensorDescription, ...] = (
    EasyTierPeerSensorDescription(
        key="peer_latency",
        translation_key="peer_latency",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MILLISECONDS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda peer: peer.latency_ms,
    ),
    EasyTierPeerSensorDescription(
        key="peer_loss",
        translation_key="peer_loss",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        value_fn=lambda peer: (
            round(peer.loss_rate * 100, 2) if peer.loss_rate is not None else None
        ),
    ),
    EasyTierPeerSensorDescription(
        key="peer_rx",
        translation_key="peer_rx",
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.BYTES,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=lambda peer: peer.rx_bytes,
    ),
    EasyTierPeerSensorDescription(
        key="peer_tx",
        translation_key="peer_tx",
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.BYTES,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=lambda peer: peer.tx_bytes,
    ),
    EasyTierPeerSensorDescription(
        key="peer_connection",
        translation_key="peer_connection",
        device_class=SensorDeviceClass.ENUM,
        options=CONNECTION_OPTIONS,
        value_fn=_peer_connection,
        attributes_fn=_peer_connection_attrs,
    ),
    EasyTierPeerSensorDescription(
        key="peer_tunnel",
        translation_key="peer_tunnel",
        device_class=SensorDeviceClass.ENUM,
        options=TUNNEL_OPTIONS,
        value_fn=_peer_tunnel,
        attributes_fn=_peer_tunnel_attrs,
    ),
    EasyTierPeerSensorDescription(
        key="peer_virtual_ipv4",
        translation_key="peer_virtual_ipv4",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda peer: peer.virtual_ipv4,
        attributes_fn=_peer_virtual_ipv4_attrs,
    ),
    EasyTierPeerSensorDescription(
        key="peer_version",
        translation_key="peer_version",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda peer: peer.version or None,
        attributes_fn=_peer_version_attrs,
    ),
    EasyTierPeerSensorDescription(
        key="peer_nat_type",
        translation_key="peer_nat_type",
        entity_category=EntityCategory.DIAGNOSTIC,
        device_class=SensorDeviceClass.ENUM,
        options=NAT_TYPE_OPTIONS,
        value_fn=_peer_nat_type,
        attributes_fn=_peer_nat_attrs,
    ),
    EasyTierPeerSensorDescription(
        key="peer_route_cost",
        translation_key="peer_route_cost",
        entity_category=EntityCategory.DIAGNOSTIC,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda peer: peer.cost,
        attributes_fn=_peer_route_cost_attrs,
    ),
    EasyTierPeerSensorDescription(
        key="peer_path_latency",
        translation_key="peer_path_latency",
        entity_category=EntityCategory.DIAGNOSTIC,
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MILLISECONDS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        value_fn=lambda peer: peer.path_latency_ms,
        attributes_fn=_peer_path_latency_attrs,
    ),
    EasyTierPeerSensorDescription(
        key="peer_next_hop",
        translation_key="peer_next_hop",
        entity_category=EntityCategory.DIAGNOSTIC,
        device_class=SensorDeviceClass.ENUM,
        options=NEXT_HOP_OPTIONS,
        value_fn=_peer_next_hop,
        attributes_fn=_peer_next_hop_attrs,
    ),
    EasyTierPeerSensorDescription(
        key="peer_node_id",
        translation_key="peer_node_id",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda peer: peer.peer_id or None,
    ),
    EasyTierPeerSensorDescription(
        key="peer_connection_count",
        translation_key="peer_connection_count",
        entity_category=EntityCategory.DIAGNOSTIC,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda peer: peer.conn_count,
    ),
    EasyTierPeerSensorDescription(
        key="peer_rx_packets",
        translation_key="peer_rx_packets",
        entity_category=EntityCategory.DIAGNOSTIC,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=lambda peer: peer.rx_packets,
    ),
    EasyTierPeerSensorDescription(
        key="peer_tx_packets",
        translation_key="peer_tx_packets",
        entity_category=EntityCategory.DIAGNOSTIC,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=lambda peer: peer.tx_packets,
    ),
)


class EasyTierNodeSensor(EasyTierEntity, SensorEntity):
    """A node level sensor."""

    entity_description: EasyTierNodeSensorDescription

    def __init__(
        self,
        coordinator: EasyTierCoordinator,
        description: EasyTierNodeSensorDescription,
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description
        self._attr_translation_key = description.translation_key or description.key

    @property
    def native_value(self) -> Any:
        if not self.coordinator.data:
            return None
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if not self.coordinator.data or not self.entity_description.attributes_fn:
            return None
        return self.entity_description.attributes_fn(self.coordinator.data)


class EasyTierPeerSensor(EasyTierPeerEntity, SensorEntity):
    """A per-peer sensor."""

    entity_description: EasyTierPeerSensorDescription

    def __init__(
        self,
        coordinator: EasyTierCoordinator,
        peer_id: int,
        description: EasyTierPeerSensorDescription,
    ) -> None:
        super().__init__(coordinator, peer_id, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        peer = self._peer
        if peer is None:
            return None
        return self.entity_description.value_fn(peer)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        peer = self._peer
        if peer is None or not self.entity_description.attributes_fn:
            return None
        return self.entity_description.attributes_fn(peer)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up EasyTier sensors."""
    coordinator: EasyTierCoordinator = entry.runtime_data

    async_add_entities(
        EasyTierNodeSensor(coordinator, description) for description in NODE_SENSORS
    )

    known_peers: set[int] = set()

    @callback
    def _add_new_peers() -> None:
        data = coordinator.data
        if not data:
            return
        new_entities = []
        for peer_id in data.peers:
            if peer_id in known_peers:
                continue
            known_peers.add(peer_id)
            new_entities.extend(
                EasyTierPeerSensor(coordinator, peer_id, description)
                for description in PEER_SENSORS
            )
        if new_entities:
            async_add_entities(new_entities)

    _add_new_peers()
    entry.async_on_unload(coordinator.async_add_listener(_add_new_peers))
