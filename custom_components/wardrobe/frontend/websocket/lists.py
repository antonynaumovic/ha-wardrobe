"""The commands for the editable lists (Types, Subtypes, Patterns, Fits, Materials, Brands): add, rename, delete an unused entry, Merge."""

from typing import Any

import probatio

from custom_components.wardrobe.catalogue import ListKind, WardrobeCatalogue
from homeassistant.components import websocket_api
import homeassistant.helpers.config_validation as cv

from .common import catalogue_command

LIST = probatio.Required("list")
LIST_KIND = probatio.Coerce(ListKind)


@websocket_api.websocket_command(
    {
        probatio.Required("type"): "wardrobe/list/add",
        LIST: LIST_KIND,
        probatio.Required("name"): cv.string,
        probatio.Optional("parent_id"): probatio.Maybe(cv.string),
    }
)
@catalogue_command
def ws_add_list_entry(catalogue: WardrobeCatalogue, msg: dict[str, Any]) -> dict[str, Any]:
    """
    Add an entry to a list; a Subtype names its Type as `parent_id`.

    Returns:
        The new entry.

    """
    return catalogue.add_list_entry(msg["list"], msg["name"], msg.get("parent_id")).as_dict()


@websocket_api.websocket_command(
    {
        probatio.Required("type"): "wardrobe/list/rename",
        LIST: LIST_KIND,
        probatio.Required("entry_id"): cv.string,
        probatio.Required("name"): cv.string,
    }
)
@catalogue_command
def ws_rename_list_entry(catalogue: WardrobeCatalogue, msg: dict[str, Any]) -> dict[str, Any]:
    """
    Rename a list entry.

    Returns:
        The entry as it is now.

    """
    return catalogue.rename_list_entry(msg["list"], msg["entry_id"], msg["name"]).as_dict()


@websocket_api.websocket_command(
    {
        probatio.Required("type"): "wardrobe/list/delete",
        LIST: LIST_KIND,
        probatio.Required("entry_id"): cv.string,
    }
)
@catalogue_command
def ws_delete_list_entry(catalogue: WardrobeCatalogue, msg: dict[str, Any]) -> None:
    """Delete a list entry no Item uses."""
    catalogue.delete_list_entry(msg["list"], msg["entry_id"])


@websocket_api.websocket_command(
    {
        probatio.Required("type"): "wardrobe/list/merge",
        LIST: LIST_KIND,
        probatio.Required("source_id"): cv.string,
        probatio.Required("target_id"): cv.string,
    }
)
@catalogue_command
def ws_merge_list_entry(catalogue: WardrobeCatalogue, msg: dict[str, Any]) -> dict[str, int]:
    """
    Merge one entry into another: every Item using the source uses the target, and the source is gone.

    Returns:
        `{"changed": n}`, the number of Items that now use the target.

    """
    return {"changed": catalogue.merge_list_entry(msg["list"], msg["source_id"], msg["target_id"])}


LIST_COMMANDS = (ws_add_list_entry, ws_rename_list_entry, ws_delete_list_entry, ws_merge_list_entry)
