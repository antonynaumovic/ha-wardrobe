"""The Item commands: add, edit, Move, Retire, bring back, and delete one added by mistake."""

from typing import Any

import probatio

from custom_components.wardrobe.catalogue import WardrobeCatalogue
from custom_components.wardrobe.catalogue.catalogue import ITEM_FIELDS
from homeassistant.components import websocket_api
import homeassistant.helpers.config_validation as cv

from .common import catalogue_command, item_view

# The catalogue checks every value; the schema only keeps out fields an Item does not have.
ITEM_FIELDS_SCHEMA = {probatio.Optional(field): cv.match_all for field in sorted(ITEM_FIELDS)}


@websocket_api.websocket_command(
    {
        probatio.Required("type"): "wardrobe/item/add",
        probatio.Required("location_id"): cv.string,
        probatio.Required("fields"): ITEM_FIELDS_SCHEMA,
    }
)
@catalogue_command
def ws_add_item(catalogue: WardrobeCatalogue, msg: dict[str, Any]) -> dict[str, Any]:
    """
    Add an Item to a Location.

    Returns:
        The new Item.

    """
    return item_view(catalogue, catalogue.add_item(msg["location_id"], msg["fields"]))


@websocket_api.websocket_command(
    {
        probatio.Required("type"): "wardrobe/item/update",
        probatio.Required("item_id"): cv.string,
        probatio.Required("changes"): ITEM_FIELDS_SCHEMA,
    }
)
@catalogue_command
def ws_update_item(catalogue: WardrobeCatalogue, msg: dict[str, Any]) -> dict[str, Any]:
    """
    Change some of an Item's fields; a field set to None is cleared.

    Returns:
        The Item as it is now.

    """
    return item_view(catalogue, catalogue.update_item(msg["item_id"], msg["changes"]))


@websocket_api.websocket_command(
    {
        probatio.Required("type"): "wardrobe/item/move",
        probatio.Required("item_id"): cv.string,
        probatio.Required("location_id"): cv.string,
    }
)
@catalogue_command
def ws_move_item(catalogue: WardrobeCatalogue, msg: dict[str, Any]) -> dict[str, Any]:
    """
    Move an Item to another Location.

    Returns:
        The Item as it is now.

    """
    return item_view(catalogue, catalogue.move_item(msg["item_id"], msg["location_id"]))


@websocket_api.websocket_command(
    {probatio.Required("type"): "wardrobe/item/retire", probatio.Required("item_id"): cv.string}
)
@catalogue_command
def ws_retire_item(catalogue: WardrobeCatalogue, msg: dict[str, Any]) -> dict[str, Any]:
    """
    Retire an Item: it leaves its Location and loses its entity, but keeps everything else.

    Returns:
        The Item as it is now.

    """
    return item_view(catalogue, catalogue.retire_item(msg["item_id"]))


@websocket_api.websocket_command(
    {
        probatio.Required("type"): "wardrobe/item/unretire",
        probatio.Required("item_id"): cv.string,
        probatio.Required("location_id"): cv.string,
    }
)
@catalogue_command
def ws_unretire_item(catalogue: WardrobeCatalogue, msg: dict[str, Any]) -> dict[str, Any]:
    """
    Bring a Retired Item back into a Location.

    Returns:
        The Item as it is now.

    """
    return item_view(catalogue, catalogue.unretire_item(msg["item_id"], msg["location_id"]))


@websocket_api.websocket_command(
    {probatio.Required("type"): "wardrobe/item/delete", probatio.Required("item_id"): cv.string}
)
@catalogue_command
def ws_delete_item(catalogue: WardrobeCatalogue, msg: dict[str, Any]) -> None:
    """Delete an Item for good, for one added by mistake."""
    catalogue.delete_item(msg["item_id"])


ITEM_COMMANDS = (ws_add_item, ws_update_item, ws_move_item, ws_retire_item, ws_unretire_item, ws_delete_item)
