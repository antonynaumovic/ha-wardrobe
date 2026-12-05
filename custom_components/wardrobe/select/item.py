"""The select entity of one Item: its value is the Item's Location, and choosing another one Moves it."""

from datetime import datetime
from typing import Any

from custom_components.wardrobe.catalogue import Item, ListKind, WardrobeCatalogueError
from custom_components.wardrobe.const import DOMAIN
from custom_components.wardrobe.coordinator import WardrobeDataUpdateCoordinator
from custom_components.wardrobe.entity import WardrobeEntity
from custom_components.wardrobe.entity_utils.photo_url import RESIGN_CHECK_INTERVAL, WardrobeSignedPhotoUrl
from homeassistant.components.select import SelectEntity
from homeassistant.core import callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.event import async_track_time_interval


class WardrobeItemSelect(SelectEntity, WardrobeEntity):
    """One Item. The name is the Item's own, which the user typed or the catalogue built, so it is not translated."""

    _attr_translation_key = "item"

    def __init__(self, coordinator: WardrobeDataUpdateCoordinator, item_id: str) -> None:
        """Show the Item with this id."""
        super().__init__(coordinator, item_id)
        self._photo_url = WardrobeSignedPhotoUrl(coordinator.hass)
        self._update_name()

    async def async_added_to_hass(self) -> None:
        """Re-check the Photo's signature daily, so the picture keeps loading after it would expire."""
        await super().async_added_to_hass()
        self.async_on_remove(async_track_time_interval(self.hass, self._async_resign_photo, RESIGN_CHECK_INTERVAL))

    @callback
    def _async_resign_photo(self, _now: datetime) -> None:
        self.async_write_ha_state()

    @property
    def _item(self) -> Item | None:
        """The Item, or None once it is gone or Retired and the entity is about to be removed."""
        item = self.catalogue.items.get(self._record_id)
        return None if item is None or item.retired else item

    def _update_name(self) -> None:
        if (item := self._item) is not None:
            self._attr_name = self.catalogue.item_name(item)

    @callback
    def _handle_coordinator_update(self) -> None:
        """Pick up a renamed Item before writing the state."""
        self._update_name()
        super()._handle_coordinator_update()

    @property
    def available(self) -> bool:
        """Whether the Item is in a Location."""
        return super().available and self._item is not None

    @property
    def entity_picture(self) -> str | None:
        """The Photo's thumbnail, at a signed address a dashboard can load."""
        item = self._item
        return self._photo_url.url(item.photo if item else None)

    @property
    def options(self) -> list[str]:
        """Every Location's name, sorted."""
        return sorted((location.name for location in self.catalogue.locations.values()), key=str.casefold)

    @property
    def current_option(self) -> str | None:
        """The name of the Location the Item is in."""
        if (item := self._item) is None or item.location_id is None:
            return None
        location = self.catalogue.locations.get(item.location_id)
        return location.name if location else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """What the Item is, for templates and automations."""
        if (item := self._item) is None:
            return {}

        def entry_name(kind: ListKind) -> str | None:
            entry_id = item.list_entry_id(kind)
            entry = self.catalogue.list_entries(kind).get(entry_id) if entry_id else None
            return entry.name if entry else None

        return {
            "type": entry_name(ListKind.TYPE),
            "subtype": entry_name(ListKind.SUBTYPE),
            "main_colour": item.main_colour.value,
            "accent_colours": [colour.value for colour in item.accent_colours],
            "pattern": entry_name(ListKind.PATTERN),
            "fit": entry_name(ListKind.FIT),
            "material": entry_name(ListKind.MATERIAL),
            "brand": entry_name(ListKind.BRAND),
            "size": item.size,
            "owner": item.owner,
            "last_moved": item.last_moved.isoformat(),
        }

    async def async_select_option(self, option: str) -> None:
        """
        Move the Item to the Location with this name.

        Raises:
            ServiceValidationError: If there is no such Location, or the catalogue refuses the Move.

        """
        location = self.catalogue.location_named(option)
        if location is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="unknown_location",
                translation_placeholders={"name": option},
            )
        try:
            self.catalogue.move_item(self._record_id, location.id)
        except WardrobeCatalogueError as error:
            raise self._refused(error) from error
