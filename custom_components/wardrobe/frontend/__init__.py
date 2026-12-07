"""
The sidebar panel and everything it talks to.

- panel.py: the panel's place in the sidebar and its built script, wardrobe-panel.js
- photo_view.py: upload and serve Photos
- websocket/: every other operation on the catalogue
"""

from homeassistant.core import HomeAssistant

from .panel import async_add_panel, async_register_panel_script, async_remove_panel
from .photo_view import WardrobePhotoUploadView, WardrobePhotoView, photo_path
from .websocket import async_register_websocket_commands

__all__ = ["async_add_panel", "async_register_frontend", "async_remove_panel", "photo_path"]


async def async_register_frontend(hass: HomeAssistant) -> None:
    """Register the views, commands and panel script once, at component level; each finds the loaded entry itself."""
    hass.http.register_view(WardrobePhotoUploadView())
    hass.http.register_view(WardrobePhotoView())
    async_register_websocket_commands(hass)
    await async_register_panel_script(hass)
