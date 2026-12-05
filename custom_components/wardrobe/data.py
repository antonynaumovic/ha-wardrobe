"""
Runtime data types for wardrobe.

Access pattern: entry.runtime_data.catalogue / .coordinator / .photos
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.loader import Integration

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
    integration: Integration
