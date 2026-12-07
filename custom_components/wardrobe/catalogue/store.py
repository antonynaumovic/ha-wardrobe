"""Persistence of the catalogue in Home Assistant's own storage."""

from collections.abc import Callable
from typing import Any

from custom_components.wardrobe.const import DOMAIN
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.storage import Store

STORAGE_KEY = f"{DOMAIN}.catalogue"
STORAGE_VERSION = 1
SAVE_DELAY = 1.0


class WardrobeCatalogueStore:
    """Read the catalogue once at setup and write it back shortly after every change."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Bind the store to this Home Assistant instance."""
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, STORAGE_KEY)

    async def async_load(self) -> dict[str, Any]:
        """
        Read the stored catalogue.

        Returns:
            The stored data, or an empty dict when nothing was saved yet.

        """
        return await self._store.async_load() or {}

    async def async_save(self, data: dict[str, Any]) -> None:
        """Write the catalogue now, in place of any write still waiting."""
        await self._store.async_save(data)

    @callback
    def async_schedule_save(self, data: Callable[[], dict[str, Any]]) -> None:
        """Write the catalogue after a short delay, so a burst of changes is one write."""
        self._store.async_delay_save(data, SAVE_DELAY)
