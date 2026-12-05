"""
Custom integration to keep a catalogue of the clothes in a household.

For more details about this integration, please refer to:
https://github.com/antonynaumovic/ha-wardrobe
"""

from typing import TYPE_CHECKING

from homeassistant.const import Platform
import homeassistant.helpers.config_validation as cv
from homeassistant.helpers.debounce import Debouncer
from homeassistant.loader import async_get_loaded_integration

from .catalogue import WardrobeCatalogue, WardrobeCatalogueStore
from .catalogue.photos import WardrobePhotos
from .const import DOMAIN, LOGGER
from .coordinator import WardrobeDataUpdateCoordinator
from .data import WardrobeData
from .frontend import async_add_panel, async_register_frontend, async_remove_panel
from .service_actions import async_setup_services

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from .data import WardrobeConfigEntry

PLATFORMS: list[Platform] = [Platform.SELECT, Platform.SENSOR]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

PHOTO_CLEANUP_COOLDOWN = 60


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """
    Register the service actions, and what the sidebar panel loads and talks to.

    Returns:
        True once everything is registered.

    """
    async_setup_services(hass)
    await async_register_frontend(hass)
    return True


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WardrobeConfigEntry,
) -> None:
    """Set up the catalogue: load it from storage, then forward every platform."""
    catalogue = WardrobeCatalogue(WardrobeCatalogueStore(hass))
    await catalogue.async_load()
    photos = WardrobePhotos(hass)

    coordinator = WardrobeDataUpdateCoordinator(hass, entry, catalogue)

    entry.runtime_data = WardrobeData(
        catalogue=catalogue,
        coordinator=coordinator,
        photos=photos,
        integration=async_get_loaded_integration(hass, entry.domain),
    )

    async def _remove_unused_photos() -> None:
        await photos.async_remove_unused({item.photo for item in catalogue.items.values() if item.photo})

    cleanup = Debouncer(hass, LOGGER, cooldown=PHOTO_CLEANUP_COOLDOWN, immediate=False, function=_remove_unused_photos)
    entry.async_on_unload(cleanup.async_shutdown)
    entry.async_on_unload(catalogue.async_add_listener(cleanup.async_schedule_call))
    cleanup.async_schedule_call()

    await coordinator.async_config_entry_first_refresh()

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    await async_add_panel(hass)
    entry.async_on_unload(lambda: async_remove_panel(hass))


async def async_unload_entry(
    hass: HomeAssistant,
    entry: WardrobeConfigEntry,
) -> None:
    """Unload a config entry."""
    await hass.config_entries.async_unload_platforms_or_raise(entry, PLATFORMS)
