"""The count sensor of one Location: how many Items are in it."""

from typing import Any

from custom_components.wardrobe.catalogue import Location
from custom_components.wardrobe.coordinator import WardrobeDataUpdateCoordinator
from custom_components.wardrobe.entity import WardrobeEntity
from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.core import callback


class WardrobeLocationCountSensor(SensorEntity, WardrobeEntity):
    """One Location. The name is the Location's own, which the user chose, so it is not translated."""

    _attr_translation_key = "location_count"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: WardrobeDataUpdateCoordinator, location_id: str) -> None:
        """Show the Location with this id."""
        super().__init__(coordinator, location_id)
        self._update_name()

    @property
    def _location(self) -> Location | None:
        return self.catalogue.locations.get(self._record_id)

    def _update_name(self) -> None:
        if (location := self._location) is not None:
            self._attr_name = location.name

    @callback
    def _handle_coordinator_update(self) -> None:
        """Pick up a renamed Location before writing the state."""
        self._update_name()
        super()._handle_coordinator_update()

    @property
    def available(self) -> bool:
        """Whether the Location still exists."""
        return super().available and self._location is not None

    @property
    def native_value(self) -> int:
        """How many Items are in the Location."""
        return len(self.catalogue.items_at(self._record_id))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """What sort of place the Location is."""
        location = self._location
        return {"kind": location.kind.value} if location else {}
