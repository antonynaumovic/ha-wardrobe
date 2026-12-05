"""`wardrobe/subscribe`: the whole catalogue now, and again after every change."""

from typing import Any

import probatio

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback

from .common import catalogue_view, loaded_catalogue, send_not_loaded


@websocket_api.websocket_command({probatio.Required("type"): "wardrobe/subscribe"})
@callback
def ws_subscribe(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """
    Send the catalogue as an event now and after every change, until the page unsubscribes.

    A catalogue of a hundred Items is a few tens of kilobytes, so every event carries all of it rather than a diff.
    """
    if (catalogue := loaded_catalogue(hass)) is None:
        send_not_loaded(connection, msg["id"])
        return

    @callback
    def send_catalogue() -> None:
        connection.send_message(websocket_api.event_message(msg["id"], catalogue_view(catalogue)))

    connection.subscriptions[msg["id"]] = catalogue.async_add_listener(send_catalogue)
    connection.send_result(msg["id"])
    send_catalogue()
