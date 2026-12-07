"""Tests that the diagnostics download holds the catalogue without anything personal."""

import json

from pytest_homeassistant.common import MockConfigEntry

from custom_components.wardrobe.diagnostics import async_get_config_entry_diagnostics
from homeassistant.core import HomeAssistant


async def test_diagnostics_hold_no_personal_text(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    """Names, owners, sizes and areas are redacted; what helps find a bug is not."""
    catalogue = init_integration.runtime_data.catalogue
    item_id = next(iter(catalogue.items))
    catalogue.update_item(item_id, {"name": "Anna's dress", "owner": "person.anna", "size": "Anna 38"})
    catalogue.add_location("Anna's shelf", "shelf", area_id="annas_room")

    diagnostics = await async_get_config_entry_diagnostics(hass, init_integration)

    assert "anna" not in json.dumps(diagnostics).lower()
    assert diagnostics["catalogue"]["items"][0]["id"] == item_id
    assert diagnostics["catalogue"]["items"][0]["main_colour"] == "navy"
