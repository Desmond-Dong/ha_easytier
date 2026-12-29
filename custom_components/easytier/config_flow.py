"""Config flow for the EasyTier integration."""

from __future__ import annotations

from collections.abc import Mapping
import logging
from typing import Any, override

import probatio

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.const import CONF_HOST
from homeassistant.core import callback
from homeassistant.data_entry_flow import AbortFlow
from homeassistant.helpers import selector

from .api import EasyTierClient, EasyTierError, uuid_to_str
from .const import (
    CONF_PORT,
    CONF_SHOW_TOPOLOGY_PANEL,
    DEFAULT_PORT,
    DEFAULT_SHOW_TOPOLOGY_PANEL,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)

STEP_USER_DATA_SCHEMA = probatio.Schema(
    {
        probatio.Required(CONF_HOST): selector.TextSelector(),
        probatio.Optional(CONF_PORT, default=DEFAULT_PORT): probatio.All(
            probatio.Coerce(int), probatio.Range(min=1, max=65535)
        ),
    }
)

OPTIONS_DATA_SCHEMA = probatio.Schema(
    {
        probatio.Required(CONF_HOST): selector.TextSelector(),
        probatio.Optional(CONF_PORT, default=DEFAULT_PORT): probatio.All(
            probatio.Coerce(int), probatio.Range(min=1, max=65535)
        ),
        probatio.Optional(
            CONF_SHOW_TOPOLOGY_PANEL, default=DEFAULT_SHOW_TOPOLOGY_PANEL
        ): selector.BooleanSelector(),
    }
)


async def _validate_connection(host: str, port: int) -> tuple[str, str]:
    """Validate the RPC portal and return (instance_id, hostname)."""
    client = EasyTierClient(host, port, timeout=5.0)
    async with client.session() as session:
        instances = await session.list_instances()
        if not instances:
            raise EasyTierError("the EasyTier node reports no network instance")
        node = await session.show_node_info(instances[0])
        return node.inst_id or uuid_to_str(instances[0]), node.hostname


def _entry_conflicts(
    entry: ConfigEntry, instance_id: str, host: str, port: int
) -> bool:
    """Return whether another entry already uses this node or RPC address."""
    if entry.unique_id == instance_id:
        return True

    coordinator = getattr(entry, "runtime_data", None)
    data = getattr(coordinator, "data", None) if coordinator else None
    if data is not None and data.node.inst_id == instance_id:
        return True

    try:
        entry_port = int(entry.data.get(CONF_PORT, DEFAULT_PORT))
    except (TypeError, ValueError):
        entry_port = DEFAULT_PORT
    entry_host = str(entry.data.get(CONF_HOST) or "").strip()
    return entry_host == host and entry_port == port


def _validate_connection_error(errors: dict[str, str], err: Exception) -> None:
    """Map a connection validation exception to a form error."""
    if isinstance(err, EasyTierError):
        _LOGGER.debug("EasyTier connection check failed: %s", err)
        errors["base"] = "cannot_connect"
    else:
        _LOGGER.exception("Unexpected error while connecting to EasyTier node")
        errors["base"] = "unknown"


def _normalize_input(
    user_input: Mapping[str, Any],
) -> tuple[str, int, dict[str, Any]]:
    """Normalize form input into config entry data."""
    host = str(user_input.get(CONF_HOST) or "").strip()
    port = int(user_input.get(CONF_PORT, DEFAULT_PORT) or DEFAULT_PORT)
    return host, port, {CONF_HOST: host, CONF_PORT: port}


class EasyTierConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for EasyTier."""

    VERSION = 1

    def _abort_if_duplicate(
        self,
        instance_id: str,
        host: str,
        port: int,
        *,
        exclude_entry_id: str | None = None,
    ) -> None:
        """Abort if this node (or RPC portal) is already configured."""
        for entry in self._async_current_entries():
            if exclude_entry_id is not None and entry.entry_id == exclude_entry_id:
                continue
            if _entry_conflicts(entry, instance_id, host, port):
                raise AbortFlow("already_configured")

    async def _async_validate(
        self,
        user_input: Mapping[str, Any],
        errors: dict[str, str],
    ) -> tuple[str, str, dict[str, Any]] | None:
        """Validate user input and return (instance_id, hostname, data)."""
        host, port, data = _normalize_input(user_input)
        if not host:
            errors["base"] = "invalid_host"
            return None

        try:
            instance_id, hostname = await _validate_connection(host, port)
        except Exception as err:  # noqa: BLE001
            _validate_connection_error(errors, err)
        else:
            return instance_id, hostname, data
        return None

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> EasyTierOptionsFlow:
        """Create the options flow for an EasyTier entry."""
        return EasyTierOptionsFlow()

    @override
    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the RPC portal address."""
        errors: dict[str, str] = {}

        if user_input is not None:
            result = await self._async_validate(user_input, errors)
            if result is not None:
                instance_id, hostname, data = result
                host = data[CONF_HOST]
                port = data[CONF_PORT]
                await self.async_set_unique_id(instance_id)
                self._abort_if_unique_id_configured()
                self._abort_if_duplicate(instance_id, host, port)
                return self.async_create_entry(
                    title=hostname or f"{host}:{port}",
                    data=data,
                )

        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                STEP_USER_DATA_SCHEMA, user_input or {}
            ),
            errors=errors,
        )

    @override
    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Update the RPC portal host or port of an entry."""
        errors: dict[str, str] = {}
        entry: ConfigEntry = self._get_reconfigure_entry()

        if user_input is not None:
            result = await self._async_validate(user_input, errors)
            if result is not None:
                instance_id, hostname, data = result
                host = data[CONF_HOST]
                port = data[CONF_PORT]
                await self.async_set_unique_id(instance_id, raise_on_progress=False)

                coordinator = getattr(entry, "runtime_data", None)
                current_data = (
                    getattr(coordinator, "data", None) if coordinator else None
                )
                current_instance_id = (
                    current_data.node.inst_id if current_data is not None else None
                )
                if current_instance_id and current_instance_id != instance_id:
                    raise AbortFlow("unique_id_mismatch")

                legacy_unique_id = (
                    f"{entry.data.get(CONF_HOST)}:"
                    f"{entry.data.get(CONF_PORT, DEFAULT_PORT)}"
                )
                if entry.unique_id not in (None, legacy_unique_id):
                    self._abort_if_unique_id_mismatch()
                # Legacy entries stored host:port as unique_id. If the node is
                # currently loaded, current_instance_id above verifies the
                # identity; if it is unreachable, reconfigure is how the user
                # points the entry at the same node's new address.

                self._abort_if_duplicate(
                    instance_id,
                    host,
                    port,
                    exclude_entry_id=entry.entry_id,
                )
                return self.async_update_reload_and_abort(
                    entry,
                    unique_id=instance_id,
                    title=hostname or f"{host}:{port}",
                    data=data,
                )

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                STEP_USER_DATA_SCHEMA, user_input or entry.data
            ),
            errors=errors,
        )


class EasyTierOptionsFlow(OptionsFlowWithReload):
    """Handle EasyTier connection and display options."""

    @override
    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage the RPC portal address and interface options."""
        errors: dict[str, str] = {}
        entry: ConfigEntry | None = getattr(self, "config_entry", None)
        if entry is None:
            return self.async_abort(reason="unknown")

        if user_input is not None:
            host, port, data = _normalize_input(user_input)
            show_panel = bool(
                user_input.get(CONF_SHOW_TOPOLOGY_PANEL, DEFAULT_SHOW_TOPOLOGY_PANEL)
            )
            current_host = str(entry.data.get(CONF_HOST) or "").strip()
            try:
                current_port = int(entry.data.get(CONF_PORT, DEFAULT_PORT))
            except (TypeError, ValueError):
                current_port = DEFAULT_PORT

            if not host:
                errors["base"] = "invalid_host"
            elif host == current_host and port == current_port:
                return self.async_create_entry(
                    data={**entry.options, CONF_SHOW_TOPOLOGY_PANEL: show_panel}
                )
            else:
                try:
                    instance_id, hostname = await _validate_connection(host, port)
                except Exception as err:  # noqa: BLE001
                    _validate_connection_error(errors, err)
                else:
                    coordinator = getattr(entry, "runtime_data", None)
                    current_data = (
                        getattr(coordinator, "data", None) if coordinator else None
                    )
                    current_instance_id = (
                        current_data.node.inst_id if current_data is not None else None
                    )
                    legacy_unique_id = f"{current_host}:{current_port}"
                    duplicate = any(
                        other.entry_id != entry.entry_id
                        and _entry_conflicts(other, instance_id, host, port)
                        for other in self.hass.config_entries.async_entries(DOMAIN)
                    )
                    if duplicate:
                        errors["base"] = "already_configured"
                    elif (
                        current_instance_id and current_instance_id != instance_id
                    ) or entry.unique_id not in (
                        None,
                        legacy_unique_id,
                        instance_id,
                    ):
                        errors["base"] = "unique_id_mismatch"
                    else:
                        updates: dict[str, Any] = {
                            "data": data,
                            "title": hostname or f"{host}:{port}",
                        }
                        if entry.unique_id in (None, legacy_unique_id):
                            updates["unique_id"] = instance_id
                        self.hass.config_entries.async_update_entry(entry, **updates)
                        return self.async_create_entry(
                            data={
                                **entry.options,
                                CONF_SHOW_TOPOLOGY_PANEL: show_panel,
                            }
                        )

        suggestions: dict[str, Any] = {
            CONF_HOST: entry.data.get(CONF_HOST, ""),
            CONF_PORT: entry.data.get(CONF_PORT, DEFAULT_PORT),
            CONF_SHOW_TOPOLOGY_PANEL: entry.options.get(
                CONF_SHOW_TOPOLOGY_PANEL, DEFAULT_SHOW_TOPOLOGY_PANEL
            ),
        }
        if user_input is not None:
            suggestions.update(user_input)
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                OPTIONS_DATA_SCHEMA, suggestions
            ),
            errors=errors,
        )
