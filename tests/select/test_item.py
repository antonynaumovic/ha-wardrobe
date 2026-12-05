"""Tests for the Item select: its value is the Location, choosing one Moves the Item, and it follows the Item."""

from datetime import timedelta
from http import HTTPStatus

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant.common import MockConfigEntry, async_fire_time_changed
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.wardrobe.const import DOMAIN
from homeassistant.components.select import ATTR_OPTION, ATTR_OPTIONS, DOMAIN as SELECT_DOMAIN, SERVICE_SELECT_OPTION
from homeassistant.const import ATTR_ENTITY_ID, ATTR_ENTITY_PICTURE
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import device_registry as dr, entity_registry as er

ENTITY_ID = "select.wardrobe_navy_striped_oxford"

pytestmark = pytest.mark.integration


async def test_item_select_shows_the_item(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    """The state is the Location's name, the options are every Location, and the attributes describe the Item."""
    state = hass.states.get(ENTITY_ID)

    assert state is not None
    assert state.state == "Bedroom wardrobe"
    assert state.attributes[ATTR_OPTIONS] == ["Bedroom wardrobe", "Laundry"]
    assert state.attributes["type"] == "Shirt"
    assert state.attributes["subtype"] == "Oxford"
    assert state.attributes["main_colour"] == "navy"
    assert state.attributes["accent_colours"] == ["white"]
    assert state.attributes["pattern"] == "Striped"
    assert state.attributes["material"] == "Cotton"
    assert state.attributes["brand"] == "Uniqlo"
    assert state.attributes["size"] == "M"


async def test_selecting_a_location_moves_the_item(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    """Choosing Laundry Moves the Item there, and the Location counts follow."""
    await hass.services.async_call(
        SELECT_DOMAIN,
        SERVICE_SELECT_OPTION,
        {ATTR_ENTITY_ID: ENTITY_ID, ATTR_OPTION: "Laundry"},
        blocking=True,
    )

    assert hass.states.get(ENTITY_ID).state == "Laundry"
    assert hass.states.get("sensor.wardrobe_laundry").state == "1"
    assert hass.states.get("sensor.wardrobe_bedroom_wardrobe").state == "0"


async def test_selecting_an_unknown_location_is_refused(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
) -> None:
    """A Location that does not exist is a translated validation error."""
    catalogue = init_integration.runtime_data.catalogue
    item = next(iter(catalogue.items.values()))
    entity = hass.data["entity_components"][SELECT_DOMAIN].get_entity(ENTITY_ID)

    with pytest.raises(ServiceValidationError) as error:
        await entity.async_select_option("Attic")

    assert error.value.translation_key == "unknown_location"
    assert catalogue.items[item.id].location_id is not None


async def test_retired_item_loses_its_entity_and_gets_it_back(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    init_integration: MockConfigEntry,
) -> None:
    """Retiring removes the entity from the registry; bringing the Item back restores it under the same id."""
    catalogue = init_integration.runtime_data.catalogue
    item = next(iter(catalogue.items.values()))
    laundry = catalogue.location_named("Laundry")
    assert laundry is not None

    catalogue.retire_item(item.id)
    await hass.async_block_till_done()

    assert hass.states.get(ENTITY_ID) is None
    assert entity_registry.async_get_entity_id(SELECT_DOMAIN, DOMAIN, item.id) is None

    catalogue.unretire_item(item.id, laundry.id)
    await hass.async_block_till_done()

    assert entity_registry.async_get_entity_id(SELECT_DOMAIN, DOMAIN, item.id) == ENTITY_ID
    assert hass.states.get(ENTITY_ID).state == "Laundry"


async def test_new_and_renamed_items_follow_the_catalogue(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
) -> None:
    """A new Item gets an entity at once; renaming an Item renames its entity but keeps its entity ID."""
    catalogue = init_integration.runtime_data.catalogue
    item = next(iter(catalogue.items.values()))
    laundry = catalogue.location_named("Laundry")
    assert laundry is not None

    catalogue.add_item(laundry.id, {"type_id": item.type_id, "main_colour": "black"})
    catalogue.update_item(item.id, {"name": "Work shirt"})
    await hass.async_block_till_done()

    assert hass.states.get("select.wardrobe_black_shirt").state == "Laundry"
    assert hass.states.get(ENTITY_ID).name == "Wardrobe Work shirt"


async def test_every_entity_belongs_to_one_wardrobe_device(
    hass: HomeAssistant,
    device_registry: dr.DeviceRegistry,
    entity_registry: er.EntityRegistry,
    init_integration: MockConfigEntry,
) -> None:
    """The Item selects and the Location sensors share the single Wardrobe device."""
    devices = dr.async_entries_for_config_entry(device_registry, init_integration.entry_id)
    entities = er.async_entries_for_config_entry(entity_registry, init_integration.entry_id)

    assert len(devices) == 1
    assert devices[0].entry_type is dr.DeviceEntryType.SERVICE
    assert {entity.device_id for entity in entities} == {devices[0].id}
    assert len(entities) == 3


async def test_item_photo_is_a_signed_entity_picture(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    hass_client_no_auth: ClientSessionGenerator,
    freezer: FrozenDateTimeFactory,
    png_bytes: bytes,
) -> None:
    """The Photo's thumbnail is the picture, at a signed address that loads without logging in and stays put."""
    catalogue = init_integration.runtime_data.catalogue
    assert ATTR_ENTITY_PICTURE not in hass.states.get(ENTITY_ID).attributes
    photo_id = await init_integration.runtime_data.photos.async_add(png_bytes)
    catalogue.add_photo(photo_id)
    item_id = next(iter(catalogue.items))

    catalogue.update_item(item_id, {"photo": photo_id})
    await hass.async_block_till_done()

    picture = hass.states.get(ENTITY_ID).attributes[ATTR_ENTITY_PICTURE]
    assert picture.startswith(f"/api/wardrobe/photos/{photo_id}?size=thumb&authSig=")
    client = await hass_client_no_auth()
    response = await client.get(picture)
    assert response.status == HTTPStatus.OK
    assert response.content_type == "image/jpeg"

    freezer.tick(timedelta(days=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get(ENTITY_ID).attributes[ATTR_ENTITY_PICTURE] == picture

    freezer.tick(timedelta(days=23))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    resigned = hass.states.get(ENTITY_ID).attributes[ATTR_ENTITY_PICTURE]
    assert resigned != picture
    assert resigned.startswith(f"/api/wardrobe/photos/{photo_id}?size=thumb&authSig=")

    catalogue.update_item(item_id, {"photo": None})
    await hass.async_block_till_done()
    assert ATTR_ENTITY_PICTURE not in hass.states.get(ENTITY_ID).attributes
