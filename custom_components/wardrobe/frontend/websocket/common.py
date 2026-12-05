"""What every websocket command shares: finding the loaded catalogue, reporting a refusal, and the shapes it sends."""

from collections.abc import Callable
import functools
from typing import Any

from custom_components.wardrobe.catalogue import (
    Colour,
    Item,
    ListKind,
    LocationKind,
    WardrobeCatalogue,
    WardrobeCatalogueError,
    WardrobeNotFoundError,
)
from custom_components.wardrobe.const import DOMAIN
from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback

type CatalogueCommand = Callable[[WardrobeCatalogue, dict[str, Any]], Any]


def loaded_catalogue(hass: HomeAssistant) -> WardrobeCatalogue | None:
    """
    Return the catalogue of the loaded entry.

    Returns:
        The catalogue, or None while Wardrobe is not loaded.

    """
    for entry in hass.config_entries.async_loaded_entries(DOMAIN):
        return entry.runtime_data.catalogue
    return None


def send_not_loaded(connection: websocket_api.ActiveConnection, msg_id: int) -> None:
    """Answer that there is no catalogue to work on."""
    connection.send_error(
        msg_id,
        websocket_api.ERR_NOT_FOUND,
        "Wardrobe is not loaded",
        translation_key="not_loaded",
        translation_domain=DOMAIN,
    )


def catalogue_command(func: CatalogueCommand) -> websocket_api.const.WebSocketCommandHandler:
    """
    Run a command against the loaded catalogue and send what it returns, or why the catalogue refused it.

    The error code is the refusal's translation key, so the page can tell refusals apart without parsing text.

    Returns:
        The websocket handler.

    """

    @callback
    @functools.wraps(func)
    def handler(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
        if (catalogue := loaded_catalogue(hass)) is None:
            send_not_loaded(connection, msg["id"])
            return
        try:
            result = func(catalogue, msg)
        except WardrobeCatalogueError as error:
            connection.send_error(
                msg["id"],
                websocket_api.ERR_NOT_FOUND if isinstance(error, WardrobeNotFoundError) else error.translation_key,
                str(error),
                translation_key=error.translation_key,
                translation_domain=DOMAIN,
                translation_placeholders=error.placeholders,
            )
            return
        connection.send_result(msg["id"], result)

    return handler


def item_view(catalogue: WardrobeCatalogue, item: Item) -> dict[str, Any]:
    """
    Return an Item as the page shows it: its stored fields, the name it goes by, and whether it is Retired.

    Returns:
        A JSON-serializable dict.

    """
    return {**item.as_dict(), "display_name": catalogue.item_name(item), "retired": item.retired}


def catalogue_view(catalogue: WardrobeCatalogue) -> dict[str, Any]:
    """
    Return everything the page needs to draw the catalogue, including the fixed choices it offers.

    Returns:
        A JSON-serializable dict.

    """
    return {
        "locations": [
            {**location.as_dict(), "item_count": len(catalogue.items_at(location.id))}
            for location in catalogue.locations.values()
        ],
        "items": [item_view(catalogue, item) for item in catalogue.items.values()],
        "lists": {
            kind.value: [entry.as_dict() for entry in catalogue.list_entries(kind).values()] for kind in ListKind
        },
        "colours": [colour.value for colour in Colour],
        "location_kinds": [kind.value for kind in LocationKind],
    }
