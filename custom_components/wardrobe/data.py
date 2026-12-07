"""
Runtime data types for wardrobe.

Access pattern: entry.runtime_data.catalogue / .coordinator / .photos
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from .const import DOMAIN

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant

    from .catalogue import WardrobeCatalogue
    from .catalogue.photos import WardrobePhotos
    from .coordinator import WardrobeDataUpdateCoordinator


type WardrobeConfigEntry = ConfigEntry[WardrobeData]


@dataclass
class WardrobeData:
    """Runtime data stored on the config entry after a successful setup."""

    catalogue: WardrobeCatalogue
    coordinator: WardrobeDataUpdateCoordinator
    photos: WardrobePhotos


def loaded_data(hass: HomeAssistant) -> WardrobeData | None:
    """
    Return the runtime data of the single entry, for what is registered at component level.

    Returns:
        The runtime data, or None while Wardrobe is not loaded.

    """
    for entry in hass.config_entries.async_loaded_entries(DOMAIN):
        return entry.runtime_data
    return None
