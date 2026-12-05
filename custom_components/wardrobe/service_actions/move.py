"""The Move actions: one or more Items to a Location, or everything in one Location to another."""

from typing import TYPE_CHECKING

from custom_components.wardrobe.catalogue import Location, WardrobeCatalogue, WardrobeCatalogueError
from custom_components.wardrobe.const import DOMAIN
from homeassistant.exceptions import ServiceValidationError

if TYPE_CHECKING:
    from custom_components.wardrobe.select.item import WardrobeItemSelect
    from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse

ATTR_LOCATION = "location"
ATTR_FROM_LOCATION = "from_location"
ATTR_TO_LOCATION = "to_location"


async def async_handle_move_item(entity: WardrobeItemSelect, call: ServiceCall) -> None:
    """Move one targeted Item; Home Assistant calls this once per target."""
    await entity.async_select_option(call.data[ATTR_LOCATION])


def _catalogue(hass: HomeAssistant) -> WardrobeCatalogue:
    """
    Return the catalogue of the single loaded entry.

    Raises:
        ServiceValidationError: If Wardrobe is not loaded.

    """
    for entry in hass.config_entries.async_loaded_entries(DOMAIN):
        return entry.runtime_data.catalogue
    raise ServiceValidationError(translation_domain=DOMAIN, translation_key="not_loaded")


def _location(catalogue: WardrobeCatalogue, name: str) -> Location:
    """
    Return the Location with this name.

    Raises:
        ServiceValidationError: If there is none.

    """
    if (location := catalogue.location_named(name)) is None:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="unknown_location",
            translation_placeholders={"name": name},
        )
    return location


async def async_handle_move_all(hass: HomeAssistant, call: ServiceCall) -> ServiceResponse:
    """
    Move every Item in one Location to another.

    Returns:
        How many Items were Moved.

    Raises:
        ServiceValidationError: If a Location does not exist or the catalogue refuses the Move.

    """
    catalogue = _catalogue(hass)
    source = _location(catalogue, call.data[ATTR_FROM_LOCATION])
    target = _location(catalogue, call.data[ATTR_TO_LOCATION])
    try:
        moved = catalogue.move_all(source.id, target.id)
    except WardrobeCatalogueError as error:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key=error.translation_key,
            translation_placeholders=error.placeholders or None,
        ) from error
    return {"moved": moved}
