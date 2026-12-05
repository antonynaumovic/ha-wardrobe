"""Tests for the Location count sensor: one per Location, counting its Items, following renames and deletes."""

import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.wardrobe.const import DOMAIN
from homeassistant.components.sensor import DOMAIN as SENSOR_DOMAIN
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

pytestmark = pytest.mark.integration


async def test_counts_the_items_in_each_location(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    """The wardrobe holds the one Item, the laundry none; the kind is an attribute."""
    wardrobe = hass.states.get("sensor.wardrobe_bedroom_wardrobe")
    laundry = hass.states.get("sensor.wardrobe_laundry")

    assert wardrobe is not None
    assert wardrobe.state == "1"
    assert wardrobe.attributes["kind"] == "wardrobe"
    assert wardrobe.attributes["unit_of_measurement"] == "items"
    assert laundry is not None
    assert laundry.state == "0"


async def test_follows_locations_as_they_change(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    init_integration: MockConfigEntry,
) -> None:
    """A new Location gets a sensor, a rename keeps its entity ID, and a deleted one loses its sensor."""
    catalogue = init_integration.runtime_data.catalogue
    laundry = catalogue.location_named("Laundry")
    assert laundry is not None

    hall = catalogue.add_location("Hall drawer", "drawer")
    catalogue.update_location(laundry.id, {"name": "Wash basket"})
    await hass.async_block_till_done()

    assert hass.states.get("sensor.wardrobe_hall_drawer").state == "0"
    assert hass.states.get("sensor.wardrobe_laundry").name == "Wardrobe Wash basket"

    catalogue.delete_location(hall.id)
    await hass.async_block_till_done()

    assert hass.states.get("sensor.wardrobe_hall_drawer") is None
    assert entity_registry.async_get_entity_id(SENSOR_DOMAIN, DOMAIN, hall.id) is None
