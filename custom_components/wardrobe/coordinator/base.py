"""Data update coordinator for wardrobe."""

from typing import TYPE_CHECKING

from custom_components.wardrobe.catalogue import WardrobeCatalogue
from custom_components.wardrobe.const import DOMAIN, LOGGER
from homeassistant.core import callback
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

if TYPE_CHECKING:
    from custom_components.wardrobe.data import WardrobeConfigEntry
    from homeassistant.core import HomeAssistant


class WardrobeDataUpdateCoordinator(DataUpdateCoordinator[WardrobeCatalogue]):
    """Hand the catalogue to every entity and tell them when it changes. Nothing is polled."""

    config_entry: WardrobeConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: WardrobeConfigEntry,
        catalogue: WardrobeCatalogue,
    ) -> None:
        """Set up the coordinator for the catalogue."""
        super().__init__(
            hass,
            LOGGER,
            name=DOMAIN,
            config_entry=config_entry,
            update_interval=None,
        )
        self.catalogue = catalogue
        config_entry.async_on_unload(catalogue.async_add_listener(self._async_catalogue_changed))

    async def _async_update_data(self) -> WardrobeCatalogue:
        """
        Return the catalogue, which is already in memory.

        Returns:
            The catalogue entities read from.

        """
        return self.catalogue

    @callback
    def _async_catalogue_changed(self) -> None:
        """Push the changed catalogue to every entity."""
        self.async_set_updated_data(self.catalogue)
