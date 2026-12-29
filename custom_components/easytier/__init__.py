"""The EasyTier integration."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr

from .api import EasyTierClient
from .const import (
    CONF_HOST,
    CONF_PORT,
    CONF_SHOW_TOPOLOGY_PANEL,
    DEFAULT_PORT,
    DEFAULT_SHOW_TOPOLOGY_PANEL,
    DOMAIN,
)
from .coordinator import EasyTierCoordinator
from .entity import build_node_device_info
from .topology import (
    async_add_loaded_entry,
    async_register_topology_panel,
    async_remove_loaded_entry,
)

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.BINARY_SENSOR]

_LOGGER = logging.getLogger(__name__)


def _async_update_entry_identity(
    hass: HomeAssistant, entry: ConfigEntry, coordinator: EasyTierCoordinator
) -> None:
    """Keep the config entry in sync with the node instance ID and friendly title."""
    data = coordinator.data
    if data is None:
        return

    node = data.node
    updates: dict[str, Any] = {}

    host = entry.data[CONF_HOST]
    port = entry.data.get(CONF_PORT, DEFAULT_PORT)
    legacy_title = f"{host}:{port}"
    if node.inst_id and entry.unique_id != node.inst_id:
        duplicate = next(
            (
                other
                for other in hass.config_entries.async_entries(DOMAIN)
                if other.entry_id != entry.entry_id and other.unique_id == node.inst_id
            ),
            None,
        )
        if duplicate is None:
            updates["unique_id"] = node.inst_id
        else:
            _LOGGER.warning(
                "EasyTier node %s (%s) has instance ID %s which is already used "
                "by another config entry; keeping the existing unique ID",
                node.hostname or legacy_title,
                entry.entry_id,
                node.inst_id,
            )

    if node.hostname and entry.title == legacy_title and entry.title != node.hostname:
        updates["title"] = node.hostname

    if updates:
        hass.config_entries.async_update_entry(entry, **updates)


def _is_peer_device(device: dr.DeviceEntry, entry_id: str) -> bool:
    """Return whether a main device is a legacy peer device."""
    prefix = f"{entry_id}_peer_"
    identifiers = getattr(device, "identifiers", ()) or ()
    if any(
        domain == DOMAIN and value.startswith(prefix) for domain, value in identifiers
    ):
        return True
    return getattr(device, "via_device_id", None) is not None


def _child_devices_for_entry(
    dev_reg: dr.DeviceRegistry, entry_id: str
) -> list[dr.ChildDeviceEntry]:
    """Return child devices owned by a config entry when HA supports them."""
    getter = getattr(dr, "async_child_entries_for_config_entry", None)
    if getter is None:
        return []
    return list(getter(dev_reg, entry_id))


def _migrate_node_device(
    hass: HomeAssistant,
    entry: ConfigEntry,
    coordinator: EasyTierCoordinator,
) -> list[str]:
    """Consolidate node devices and keep child devices on the canonical one.

    Older releases used host:port or the EasyTier instance UUID as the node
    device identifier. The instance UUID can change after an EasyTier restart,
    which created a second node device and left peer children attached to the
    old parent. Pick the existing node device with the most attached peers,
    move it to the stable identifier, and remove duplicates.

    Returns duplicate node device IDs that can be removed after platforms have
    moved their entities to the canonical device. Duplicates with child devices
    are removed before platform setup so their children are restored under the
    canonical parent with the same device and entity IDs.
    """
    dev_reg = dr.async_get(hass)
    stable_identifier = (DOMAIN, coordinator.device_identifier)
    main_devices = list(dr.async_entries_for_config_entry(dev_reg, entry.entry_id))
    node_candidates = [
        device for device in main_devices if not _is_peer_device(device, entry.entry_id)
    ]
    if not node_candidates:
        return []

    child_devices = _child_devices_for_entry(dev_reg, entry.entry_id)

    def attached_peer_count(device: dr.DeviceEntry) -> int:
        child_count = sum(
            1
            for child in child_devices
            if getattr(child, "parent_device_id", None) == device.id
        )
        legacy_count = sum(
            1
            for other in main_devices
            if getattr(other, "via_device_id", None) == device.id
        )
        return child_count + legacy_count

    canonical = max(
        node_candidates,
        key=lambda device: (
            attached_peer_count(device),
            stable_identifier in (getattr(device, "identifiers", ()) or ()),
        ),
    )

    deferred_removals: list[str] = []
    child_parent_ids = {
        getattr(child, "parent_device_id", None) for child in child_devices
    }
    for device in node_candidates:
        if device.id == canonical.id:
            continue
        if device.id in child_parent_ids:
            _LOGGER.debug(
                "Removing duplicate EasyTier node device %s for entry %s",
                device.id,
                entry.entry_id,
            )
            dev_reg.async_remove_device(device.id)
        else:
            deferred_removals.append(device.id)

    if getattr(canonical, "identifiers", None) != {stable_identifier}:
        dev_reg.async_update_device(canonical.id, new_identifiers={stable_identifier})

    # A child device can't be reparented directly. Remove any remaining child
    # devices attached to another parent; the platforms restore them under the
    # canonical node device with the same device and entity IDs.
    for child in _child_devices_for_entry(dev_reg, entry.entry_id):
        if getattr(child, "parent_device_id", None) != canonical.id:
            _LOGGER.debug(
                "Reparenting EasyTier child device %s from %s to %s",
                child.id,
                getattr(child, "parent_device_id", None),
                canonical.id,
            )
            dev_reg.async_remove_device(child.id)

    return deferred_removals


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up EasyTier from a config entry."""
    host = entry.data[CONF_HOST]
    port = entry.data.get(CONF_PORT, DEFAULT_PORT)
    client = EasyTierClient(host, port)
    coordinator = EasyTierCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator
    _async_update_entry_identity(hass, entry, coordinator)
    deferred_duplicate_ids = _migrate_node_device(hass, entry, coordinator)

    # Register the node device before platforms so peer devices can link to it
    # as child devices (parent_device_id) or via_device_id on older HA.
    dev_reg = dr.async_get(hass)
    node_device = dev_reg.async_get_or_create_from_info(
        config_entry_id=entry.entry_id,
        device_info=build_node_device_info(coordinator),
    )
    coordinator.node_device_id = node_device.id

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Duplicate node devices without child devices were left in place while
    # the platforms moved their entities to the canonical node device.
    for device_id in deferred_duplicate_ids:
        if dev_reg.async_get(device_id) is not None:
            dev_reg.async_remove_device(device_id)

    show_panel = bool(
        entry.options.get(CONF_SHOW_TOPOLOGY_PANEL, DEFAULT_SHOW_TOPOLOGY_PANEL)
    )
    if show_panel:
        try:
            await async_register_topology_panel(hass)
        except Exception as err:  # noqa: BLE001 - optional UI must not block setup
            _LOGGER.warning("Unable to register EasyTier topology panel: %s", err)
    async_add_loaded_entry(hass, entry.entry_id, show_panel=show_panel)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        async_remove_loaded_entry(hass, entry.entry_id)
    return unloaded
