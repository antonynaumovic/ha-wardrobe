"""Select platform for wardrobe: one select entity per Item that is not Retired."""

from typing import TYPE_CHECKING

from custom_components.wardrobe.entity_utils.sync import async_keep_entities_in_step
from homeassistant.const import Platform

from .item import WardrobeItemSelect

# Selecting an option Moves the Item, so writes go one at a time.
PARALLEL_UPDATES = 1

if TYPE_CHECKING:
    from custom_components.wardrobe.data import WardrobeConfigEntry
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WardrobeConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the select platform, and keep one entity per Item as Items are added, Retired and brought back."""
    coordinator = entry.runtime_data.coordinator
    async_keep_entities_in_step(
        coordinator,
        Platform.SELECT,
        lambda: [item.id for item in coordinator.data.items.values() if not item.retired],
        lambda item_id: WardrobeItemSelect(coordinator, item_id),
        async_add_entities,
    )
