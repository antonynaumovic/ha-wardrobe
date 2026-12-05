"""Sensor platform for wardrobe: one count sensor per Location."""

from typing import TYPE_CHECKING

from custom_components.wardrobe.entity_utils.sync import async_keep_entities_in_step
from homeassistant.const import Platform

from .location_count import WardrobeLocationCountSensor

# Read-only: the counts come from the catalogue in memory.
PARALLEL_UPDATES = 0

if TYPE_CHECKING:
    from custom_components.wardrobe.data import WardrobeConfigEntry
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WardrobeConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensor platform, and keep one count sensor per Location as Locations come and go."""
    coordinator = entry.runtime_data.coordinator
    async_keep_entities_in_step(
        coordinator,
        Platform.SENSOR,
        lambda: list(coordinator.data.locations),
        lambda location_id: WardrobeLocationCountSensor(coordinator, location_id),
        async_add_entities,
    )
