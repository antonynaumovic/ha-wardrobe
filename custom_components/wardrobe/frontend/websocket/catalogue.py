"""`wardrobe/subscribe`: the whole catalogue now, and again after every change."""

from typing import Any

import probatio

from custom_components.wardrobe.catalogue import WardrobeCatalogue
from custom_components.wardrobe.const import SIGNAL_CATALOGUE
from custom_components.wardrobe.data import loaded_data
from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .common import catalogue_view, send_not_loaded


@websocket_api.websocket_command({probatio.Required("type"): "wardrobe/subscribe"})
@callback
def ws_subscribe(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """
    Send the catalogue as an event now and after every change, until the page unsubscribes.

    A catalogue of a hundred Items is a few tens of kilobytes, so every event carries all of it rather than a diff.
    """
    if (data := loaded_data(hass)) is None:
        send_not_loaded(connection, msg["id"])
        return

    @callback
    def send_catalogue(catalogue: WardrobeCatalogue) -> None:
        connection.send_message(websocket_api.event_message(msg["id"], catalogue_view(catalogue)))

    connection.subscriptions[msg["id"]] = async_dispatcher_connect(hass, SIGNAL_CATALOGUE, send_catalogue)
    connection.send_result(msg["id"])
    send_catalogue(data.catalogue)
