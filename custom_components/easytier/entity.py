"""Base entity classes for the EasyTier integration."""

from __future__ import annotations

from typing import Any

from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import slugify

from .const import DOMAIN, MANUFACTURER, MODEL
from .coordinator import EasyTierCoordinator, PeerData

# HA 2026.11+ exposes ChildDeviceInfo (lightweight sub-devices). Peer devices
# use it so they nest under the node device on the integration page; older
# releases fall back to DeviceInfo.via_device_id.
HAS_CHILD_DEVICE_INFO = hasattr(dr, "ChildDeviceInfo")


def build_node_device_info(coordinator: EasyTierCoordinator) -> DeviceInfo:
    """Build the device info of the EasyTier node (RPC portal) itself."""
    data = coordinator.data
    node = data.node if data else None
    return DeviceInfo(
        identifiers={(DOMAIN, coordinator.device_identifier)},
        name=(
            node.hostname
            if node and node.hostname
            else f"EasyTier {coordinator.client.host}"
        ),
        manufacturer=MANUFACTURER,
        model=MODEL,
        sw_version=node.version if node and node.version else None,
        entry_type=DeviceEntryType.SERVICE,
    )


class EasyTierEntity(CoordinatorEntity[EasyTierCoordinator]):
    """Base entity attached to the EasyTier node device."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: EasyTierCoordinator, key: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_suggested_object_id = f"{self._node_slug}_{key}"

    @property
    def _node_slug(self) -> str:
        data = self.coordinator.data
        if data and data.node.hostname:
            return slugify(data.node.hostname) or "easytier"
        return "easytier"

    @property
    def device_info(self) -> DeviceInfo:
        return build_node_device_info(self.coordinator)


class EasyTierPeerEntity(EasyTierEntity):
    """Base entity for a dynamic per-peer sensor, attached to its own device."""

    def __init__(
        self,
        coordinator: EasyTierCoordinator,
        peer_id: int,
        key: str,
    ) -> None:
        super().__init__(coordinator, f"peer_{peer_id}_{key}")
        self.peer_id = peer_id
        self._last_peer: PeerData | None = None
        if coordinator.data is not None:
            self._last_peer = coordinator.data.peers.get(peer_id)
        self._attr_translation_key = key
        self._attr_suggested_object_id = (
            f"{self._peer_slug}_{key.removeprefix('peer_')}"
        )

    @property
    def _peer(self) -> PeerData | None:
        data = self.coordinator.data
        if not data:
            return None
        peer = data.peers.get(self.peer_id)
        if peer is not None:
            self._last_peer = peer
        return peer

    @property
    def _device_peer(self) -> PeerData | None:
        """Peer data for device info, keeping the last known values."""
        peer = self._peer
        return peer if peer is not None else self._last_peer

    @property
    def _peer_slug(self) -> str:
        peer = self._device_peer
        if peer and peer.hostname:
            return slugify(peer.hostname) or f"peer_{self.peer_id}"
        return f"peer_{self.peer_id}"

    @property
    def device_info(self) -> Any:
        peer = self._device_peer
        identifiers = {
            (DOMAIN, f"{self.coordinator.entry.entry_id}_peer_{self.peer_id}")
        }
        name = peer.hostname if peer and peer.hostname else f"Peer {self.peer_id}"
        node_device_id = self.coordinator.node_device_id
        if HAS_CHILD_DEVICE_INFO and node_device_id is not None:
            # Child devices are grouped under their parent on the integration
            # page and do not carry manufacturer/model/sw_version metadata; the
            # peer version remains available as the Version sensor.
            return dr.ChildDeviceInfo(
                identifiers=identifiers,
                parent_device_id=node_device_id,
                name=name,
            )
        kwargs: dict[str, Any] = {
            "identifiers": identifiers,
            "name": name,
            "manufacturer": MANUFACTURER,
            "model": MODEL,
            "sw_version": peer.version if peer and peer.version else None,
            "entry_type": DeviceEntryType.SERVICE,
        }
        if node_device_id is not None:
            kwargs["via_device_id"] = node_device_id
        return DeviceInfo(**kwargs)

    @property
    def available(self) -> bool:
        return super().available and self._peer is not None
