"""Tests for the move_item and move_all actions."""

import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.wardrobe.const import DOMAIN
from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError

ITEM = "select.wardrobe_navy_striped_oxford"

pytestmark = pytest.mark.integration


async def test_move_item(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    """move_item Moves every targeted Item; calling it twice changes nothing more."""
    for _ in range(2):
        await hass.services.async_call(
            DOMAIN,
            "move_item",
            {ATTR_ENTITY_ID: ITEM, "location": "laundry"},
            blocking=True,
        )

    assert hass.states.get(ITEM).state == "Laundry"
    assert hass.states.get("sensor.wardrobe_laundry").state == "1"


async def test_move_item_to_an_unknown_location(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    """A Location that does not exist is a translated validation error."""
    with pytest.raises(ServiceValidationError) as error:
        await hass.services.async_call(
            DOMAIN,
            "move_item",
            {ATTR_ENTITY_ID: ITEM, "location": "Attic"},
            blocking=True,
        )

    assert error.value.translation_key == "unknown_location"


async def test_move_all(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    """move_all empties one Location into another and reports how many Items went."""
    response = await hass.services.async_call(
        DOMAIN,
        "move_all",
        {"from_location": "Bedroom wardrobe", "to_location": "Laundry"},
        blocking=True,
        return_response=True,
    )

    assert response == {"moved": 1}
    assert hass.states.get("sensor.wardrobe_bedroom_wardrobe").state == "0"
    assert hass.states.get(ITEM).state == "Laundry"


@pytest.mark.parametrize(
    ("data", "key"),
    [
        ({"from_location": "Attic", "to_location": "Laundry"}, "unknown_location"),
        ({"from_location": "Laundry", "to_location": "Attic"}, "unknown_location"),
    ],
)
async def test_move_all_refuses_unknown_locations(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    data: dict[str, str],
    key: str,
) -> None:
    """Either Location missing is a translated validation error, and nothing moves."""
    with pytest.raises(ServiceValidationError) as error:
        await hass.services.async_call(DOMAIN, "move_all", data, blocking=True)

    assert error.value.translation_key == key
    assert hass.states.get(ITEM).state == "Bedroom wardrobe"


async def test_move_all_without_a_loaded_entry(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    """With Wardrobe unloaded, the action explains why it cannot run."""
    await hass.config_entries.async_unload(init_integration.entry_id)
    await hass.async_block_till_done()

    with pytest.raises(ServiceValidationError) as error:
        await hass.services.async_call(
            DOMAIN,
            "move_all",
            {"from_location": "Laundry", "to_location": "Bedroom wardrobe"},
            blocking=True,
        )

    assert error.value.translation_key == "not_loaded"
