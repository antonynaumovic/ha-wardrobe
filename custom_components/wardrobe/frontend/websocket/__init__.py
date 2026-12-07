"""
The websocket commands the sidebar page uses, every one named `wardrobe/...`.

- catalogue.py: `subscribe`, the whole catalogue now and after every change
- items.py: `item/add`, `update`, `move`, `retire`, `unretire`, `delete`
- locations.py: `location/add`, `update`, `move_all`, `delete`
- lists.py: `list/add`, `rename`, `delete`, `merge`
- common.py: finding the catalogue, reporting refusals, and the shapes sent

Photos are added over HTTP instead (`photo_view.py`), because a picture does not fit a websocket message well.
"""

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback

from .catalogue import ws_subscribe
from .items import ITEM_COMMANDS
from .lists import LIST_COMMANDS
from .locations import LOCATION_COMMANDS


@callback
def async_register_websocket_commands(hass: HomeAssistant) -> None:
    """Register every command once, at component level; each looks up the loaded entry when called."""
    for command in (ws_subscribe, *ITEM_COMMANDS, *LOCATION_COMMANDS, *LIST_COMMANDS):
        websocket_api.async_register_command(hass, command)
