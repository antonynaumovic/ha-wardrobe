"""Tests for the sidebar panel: in the sidebar while the catalogue is loaded, and its script served."""

from http import HTTPStatus

import pytest
from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.wardrobe.frontend.panel import PANEL_URL_PATH, SCRIPT_URL
from homeassistant.components.frontend import DATA_PANELS
from homeassistant.core import HomeAssistant

pytestmark = pytest.mark.integration


async def test_panel_follows_the_entry(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    """The panel is in everyone's sidebar while the catalogue is loaded, and leaves when it unloads."""
    panel = hass.data[DATA_PANELS][PANEL_URL_PATH]

    assert panel.sidebar_title == "Wardrobe"
    assert panel.require_admin is False
    custom = panel.config["_panel_custom"]
    assert custom["name"] == "wardrobe-panel"
    assert custom["module_url"].startswith(f"{SCRIPT_URL}?v=")

    await hass.config_entries.async_unload(init_integration.entry_id)

    assert PANEL_URL_PATH not in hass.data[DATA_PANELS]

    await hass.config_entries.async_setup(init_integration.entry_id)

    assert PANEL_URL_PATH in hass.data[DATA_PANELS]


async def test_panel_script_is_served(
    hass: HomeAssistant, init_integration: MockConfigEntry, hass_client: ClientSessionGenerator
) -> None:
    """The built script is served as JavaScript at the address the panel loads it from."""
    client = await hass_client()

    response = await client.get(hass.data[DATA_PANELS][PANEL_URL_PATH].config["_panel_custom"]["module_url"])

    assert response.status == HTTPStatus.OK
    assert "javascript" in response.content_type
    assert "wardrobe-panel" in await response.text()
