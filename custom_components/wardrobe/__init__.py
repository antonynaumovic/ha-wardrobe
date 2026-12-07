"""
Custom integration to keep a catalogue of the clothes in a household.

For more details about this integration, please refer to:
https://github.com/antonynaumovic/ha-wardrobe
"""

from datetime import datetime, timedelta
from typing import TYPE_CHECKING

from homeassistant.const import Platform
from homeassistant.core import Event, callback
import homeassistant.helpers.config_validation as cv
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.entity_registry import EVENT_ENTITY_REGISTRY_UPDATED, EventEntityRegistryUpdatedData
from homeassistant.helpers.event import async_track_time_interval

from .catalogue import WardrobeCatalogue, WardrobeCatalogueStore
from .catalogue.photos import WardrobePhotos
from .const import DOMAIN, SIGNAL_CATALOGUE
from .coordinator import WardrobeDataUpdateCoordinator
from .data import WardrobeData
from .frontend import async_add_panel, async_register_frontend, async_remove_panel
from .service_actions import async_setup_services

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from .data import WardrobeConfigEntry

PLATFORMS: list[Platform] = [Platform.SELECT, Platform.SENSOR]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

PHOTO_CLEANUP_INTERVAL = timedelta(hours=1)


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
    )

    async def _delete_expired_photos(_now: datetime) -> None:
        await photos.async_delete(catalogue.take_expired_photos())

    entry.async_on_unload(async_track_time_interval(hass, _delete_expired_photos, PHOTO_CLEANUP_INTERVAL))

    @callback
    def _follow_renamed_person(event: Event[EventEntityRegistryUpdatedData]) -> None:
        if event.data["action"] == "update" and (old := event.data.get("old_entity_id")):
            catalogue.rename_owner(old, event.data["entity_id"])

    entry.async_on_unload(hass.bus.async_listen(EVENT_ENTITY_REGISTRY_UPDATED, _follow_renamed_person))

    await coordinator.async_config_entry_first_refresh()

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    await async_add_panel(hass)
    entry.async_on_unload(lambda: async_remove_panel(hass))

    @callback
    def _send_catalogue() -> None:
        async_dispatcher_send(hass, SIGNAL_CATALOGUE, catalogue)

    entry.async_on_unload(catalogue.async_add_listener(_send_catalogue))
    _send_catalogue()


async def async_unload_entry(
    hass: HomeAssistant,
    entry: WardrobeConfigEntry,
) -> None:
    """Unload a config entry."""
    await hass.config_entries.async_unload_platforms_or_raise(entry, PLATFORMS)
    await entry.runtime_data.catalogue.async_save()
