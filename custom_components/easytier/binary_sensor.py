"""Binary sensor platform for the EasyTier integration."""

from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import EasyTierCoordinator
from .entity import EasyTierEntity, EasyTierPeerEntity

PARALLEL_UPDATES = 0


class EasyTierOnlineBinarySensor(EasyTierEntity, BinarySensorEntity):
    """Connectivity of the EasyTier node (RPC portal reachable)."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    def __init__(self, coordinator: EasyTierCoordinator) -> None:
        super().__init__(coordinator, "online")

    @property
    def available(self) -> bool:
        # Keep the entity available so a failed refresh shows "off" instead of
        # "unavailable" for the connectivity sensor.
        return True

    @property
    def is_on(self) -> bool:
        return self.coordinator.last_update_success


class EasyTierPeerOnlineBinarySensor(EasyTierPeerEntity, BinarySensorEntity):
    """Connectivity of an EasyTier peer (present in ListPeer)."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    def __init__(self, coordinator: EasyTierCoordinator, peer_id: int) -> None:
        super().__init__(coordinator, peer_id, "peer_online")

    @property
    def available(self) -> bool:
        # Keep the entity available so a disappeared peer shows "off" instead
        # of "unavailable" for the connectivity sensor.
        return True

    @property
    def is_on(self) -> bool:
        return self.coordinator.last_update_success and self._peer is not None


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up EasyTier binary sensors."""
    coordinator: EasyTierCoordinator = entry.runtime_data
    async_add_entities([EasyTierOnlineBinarySensor(coordinator)])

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
            new_entities.append(EasyTierPeerOnlineBinarySensor(coordinator, peer_id))
        if new_entities:
            async_add_entities(new_entities)

    _add_new_peers()
    entry.async_on_unload(coordinator.async_add_listener(_add_new_peers))
