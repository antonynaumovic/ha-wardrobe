"""Base entity class for wardrobe."""

from custom_components.wardrobe.catalogue import WardrobeCatalogue, WardrobeCatalogueError
from custom_components.wardrobe.const import DOMAIN
from custom_components.wardrobe.coordinator import WardrobeDataUpdateCoordinator
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity


class WardrobeEntity(CoordinatorEntity[WardrobeDataUpdateCoordinator]):
    """
    Base entity: one Wardrobe device for every entity, and a unique ID that is a catalogue record's own id.

    The id of an Item or a Location is generated when it is created and never changes, so renaming either keeps its
    entity.
    """

    _attr_has_entity_name = True

    def __init__(self, coordinator: WardrobeDataUpdateCoordinator, record_id: str) -> None:
        """Attach the entity to the catalogue record it shows."""
        super().__init__(coordinator)
        self._record_id = record_id
        self._attr_unique_id = record_id
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.config_entry.entry_id)},
            name=coordinator.config_entry.title,
            entry_type=DeviceEntryType.SERVICE,
        )

    @property
    def catalogue(self) -> WardrobeCatalogue:
        """The catalogue this entity reads."""
        return self.coordinator.data

    @staticmethod
    def _refused(error: WardrobeCatalogueError) -> ServiceValidationError:
        """
        Turn a change the catalogue refused into the error the user sees.

        Returns:
            A translated ServiceValidationError.

        """
        return ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key=error.translation_key,
            translation_placeholders=error.placeholders or None,
        )
