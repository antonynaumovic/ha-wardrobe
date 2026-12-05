"""Service action registration for wardrobe."""

from typing import TYPE_CHECKING

import probatio

from custom_components.wardrobe.const import DOMAIN
from homeassistant.const import Platform
from homeassistant.core import SupportsResponse, callback
from homeassistant.helpers import config_validation as cv, service

from .move import ATTR_FROM_LOCATION, ATTR_LOCATION, ATTR_TO_LOCATION, async_handle_move_all, async_handle_move_item

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse

SERVICE_MOVE_ALL = "move_all"
SERVICE_MOVE_ITEM = "move_item"

MOVE_ALL_SCHEMA = probatio.Schema(
    {
        probatio.Required(ATTR_FROM_LOCATION): cv.string,
        probatio.Required(ATTR_TO_LOCATION): cv.string,
    },
)


@callback
def async_setup_services(hass: HomeAssistant) -> None:
    """Register the integration's service actions once, at component level."""

    async def handle_move_all(call: ServiceCall) -> ServiceResponse:
        """
        Run the move_all action.

        Returns:
            How many Items were Moved.

        """
        return await async_handle_move_all(hass, call)

    service.async_register_platform_entity_service(
        hass,
        DOMAIN,
        SERVICE_MOVE_ITEM,
        entity_domain=Platform.SELECT,
        schema={probatio.Required(ATTR_LOCATION): cv.string},
        func=async_handle_move_item,
    )

    if not hass.services.has_service(DOMAIN, SERVICE_MOVE_ALL):
        hass.services.async_register(
            DOMAIN,
            SERVICE_MOVE_ALL,
            handle_move_all,
            schema=MOVE_ALL_SCHEMA,
            supports_response=SupportsResponse.OPTIONAL,
        )
