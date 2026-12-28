"""Diagnostics support for the EasyTier integration."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import CONF_HOST, CONF_PORT
from .coordinator import EasyTierCoordinator

TO_REDACT = {
    "config",
    "network_secret",
    "network_name",
    "auth_token",
    "password",
    "secret",
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry, with secrets redacted."""
    coordinator: EasyTierCoordinator | None = getattr(entry, "runtime_data", None)
    data = coordinator.data if coordinator is not None else None

    diagnostics: dict[str, Any] = {
        "entry": {
            "host": entry.data.get(CONF_HOST),
            "port": entry.data.get(CONF_PORT),
        },
        "last_update_success": (
            coordinator.last_update_success if coordinator is not None else None
        ),
        "device_identifier": (
            coordinator.device_identifier if coordinator is not None else None
        ),
    }

    if data is not None:
        node = asdict(data.node)
        # The raw node config contains the network secret and is never stored
        # on NodeInfo; keep an explicit redaction marker in diagnostics.
        node["config"] = "**REDACTED**"
        diagnostics["node"] = node
        diagnostics["peers"] = [asdict(peer) for peer in data.peers.values()]
        diagnostics["routes"] = [asdict(route) for route in data.routes.values()]
        if data.meta is not None:
            diagnostics["instance_meta"] = asdict(data.meta)
        diagnostics["connectors"] = [asdict(connector) for connector in data.connectors]

    return async_redact_data(diagnostics, TO_REDACT)
