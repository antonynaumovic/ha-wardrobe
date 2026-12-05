"""
The sidebar panel: serve its built script, and show it in the sidebar while the catalogue is loaded.

The script is built from the repository root's `frontend/` by `npm run build` there and committed, so installing the
integration needs no build tools.
"""

import hashlib
from pathlib import Path

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant, callback

PANEL_URL_PATH = "wardrobe"
PANEL_ICON = "mdi:hanger"
PANEL_TITLE = "Wardrobe"
WEBCOMPONENT = "wardrobe-panel"
SCRIPT = Path(__file__).parent / "wardrobe-panel.js"
SCRIPT_URL = "/wardrobe_panel/wardrobe-panel.js"


def _version() -> str:
    """Return a short hash of the built script, so a browser fetches it again after every rebuild or update."""
    return hashlib.sha256(SCRIPT.read_bytes()).hexdigest()[:12]


async def async_register_panel_script(hass: HomeAssistant) -> None:
    """Serve the built script once per run; the `?v=` in the panel's address makes caching it safe."""
    await hass.http.async_register_static_paths([StaticPathConfig(SCRIPT_URL, str(SCRIPT), cache_headers=True)])


async def async_add_panel(hass: HomeAssistant) -> None:
    """Show the panel in the sidebar of everyone, since everyone can do everything in the Wardrobe."""
    version = await hass.async_add_executor_job(_version)
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL_URL_PATH,
        webcomponent_name=WEBCOMPONENT,
        sidebar_title=PANEL_TITLE,
        sidebar_icon=PANEL_ICON,
        module_url=f"{SCRIPT_URL}?v={version}",
        require_admin=False,
    )


@callback
def async_remove_panel(hass: HomeAssistant) -> None:
    """Take the panel out of the sidebar when the catalogue unloads."""
    frontend.async_remove_panel(hass, PANEL_URL_PATH, warn_if_unknown=False)
