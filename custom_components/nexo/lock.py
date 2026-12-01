"""Nexo Lock Entity."""

from __future__ import annotations

import logging
from typing import Final

from homeassistant.components.lock import LockEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .nexo import HANexo
from .nexo_gate import NexoGate
from .nexoBridge import NexoBridge

_LOGGER: Final = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Set up."""
    nexo: NexoBridge = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        HANexoGate(gate) for gate in nexo.get_resources_by_type(NexoGate)
    )


class HANexoGate(HANexo, LockEntity):
    """Home Assistant Nexo Gate."""

    def __init__(self, nexo_gate: NexoGate) -> None:
        """Initialize the Nexo gate."""
        super().__init__(nexo_resource=nexo_gate)
        self._nexo_gate: NexoGate = nexo_gate
        self._last_is_open: bool | None = nexo_gate.is_open

    async def async_added_to_hass(self) -> None:
        """Register for gate state changes."""
        self._nexo_gate.register_callback(self._handle_update)

    async def async_will_remove_from_hass(self) -> None:
        """Unregister the gate state callback."""
        self._nexo_gate.remove_callback(self._handle_update)

    def _handle_update(self) -> None:
        """Remember the last known position before writing the gate state."""
        is_open = self._nexo_gate.is_open
        if is_open is not None:
            self._last_is_open = is_open
        self.async_write_ha_state()

    @property
    def is_open(self) -> bool | None:
        """Return the state of the gate."""
        return self._nexo_gate.is_open

    @property
    def is_locked(self) -> bool | None:
        """Return the state of the gate."""
        is_open = self._nexo_gate.is_open
        return None if is_open is None else not is_open

    @property
    def is_opening(self) -> bool:
        """Return the state of the gate."""
        return (self._last_is_open is False) and (self._nexo_gate.is_open is None)

    @property
    def is_locking(self) -> bool:
        """Return the state of the gate."""
        return (self._last_is_open is True) and (self._nexo_gate.is_open is None)

    async def async_unlock(self, **kwargs):
        """Toggle the Nexo gate to unlock it."""
        await self._nexo_gate.async_toggle()

    async def async_lock(self, **kwargs):
        """Toggle the Nexo gate to lock it."""
        await self._nexo_gate.async_toggle()
