"""The Location commands: add, edit, move everything to another one, and delete an empty one."""

from typing import Any

import probatio

from custom_components.wardrobe.catalogue import WardrobeCatalogue
from custom_components.wardrobe.catalogue.catalogue import LOCATION_FIELDS
from homeassistant.components import websocket_api
import homeassistant.helpers.config_validation as cv

from .common import catalogue_command


@websocket_api.websocket_command(
    {
        probatio.Required("type"): "wardrobe/location/add",
        probatio.Required("name"): cv.string,
        probatio.Required("kind"): cv.string,
        probatio.Optional("area_id"): probatio.Maybe(cv.string),
    }
)
@catalogue_command
def ws_add_location(catalogue: WardrobeCatalogue, msg: dict[str, Any]) -> dict[str, Any]:
    """
    Add a Location.

    Returns:
        The new Location.

    """
    return catalogue.add_location(msg["name"], msg["kind"], msg.get("area_id")).as_dict()


@websocket_api.websocket_command(
    {
        probatio.Required("type"): "wardrobe/location/update",
        probatio.Required("location_id"): cv.string,
        probatio.Required("changes"): {probatio.Optional(field): cv.match_all for field in sorted(LOCATION_FIELDS)},
    }
)
@catalogue_command
def ws_update_location(catalogue: WardrobeCatalogue, msg: dict[str, Any]) -> dict[str, Any]:
    """
    Rename a Location, change its kind, or set or clear its area.

    Returns:
        The Location as it is now.

    """
    return catalogue.update_location(msg["location_id"], msg["changes"]).as_dict()


@websocket_api.websocket_command(
    {probatio.Required("type"): "wardrobe/location/delete", probatio.Required("location_id"): cv.string}
)
@catalogue_command
def ws_delete_location(catalogue: WardrobeCatalogue, msg: dict[str, Any]) -> None:
    """Delete a Location that holds no Items."""
    catalogue.delete_location(msg["location_id"])


@websocket_api.websocket_command(
    {
        probatio.Required("type"): "wardrobe/location/move_all",
        probatio.Required("from_location_id"): cv.string,
        probatio.Required("to_location_id"): cv.string,
    }
)
@catalogue_command
def ws_move_all(catalogue: WardrobeCatalogue, msg: dict[str, Any]) -> dict[str, int]:
    """
    Move every Item in one Location to another.

    Returns:
        How many Items were Moved.

    """
    return {"moved": catalogue.move_all(msg["from_location_id"], msg["to_location_id"])}


LOCATION_COMMANDS = (ws_add_location, ws_update_location, ws_move_all, ws_delete_location)
