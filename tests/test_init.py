"""Tests for setting up and unloading the catalogue."""

from datetime import timedelta
from pathlib import Path
from typing import Any

from freezegun.api import FrozenDateTimeFactory
from pytest_homeassistant.common import MockConfigEntry, async_fire_time_changed

from custom_components.wardrobe.catalogue.store import STORAGE_KEY
from custom_components.wardrobe.const import DOMAIN
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er


async def test_setup_and_unload(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    """An empty catalogue loads, and the entry unloads cleanly."""
    assert init_integration.state is ConfigEntryState.LOADED
    assert init_integration.runtime_data.coordinator.data is init_integration.runtime_data.catalogue

    assert await hass.config_entries.async_unload(init_integration.entry_id)
    await hass.async_block_till_done()

    assert init_integration.state is ConfigEntryState.NOT_LOADED


async def test_change_just_before_a_reload_is_kept(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    """Reloading before the delayed write has run does not lose the last change."""
    init_integration.runtime_data.catalogue.add_location("Suitcase", "away")

    assert await hass.config_entries.async_reload(init_integration.entry_id)

    assert init_integration.runtime_data.catalogue.location_named("Suitcase")


async def test_lost_catalogue_file_costs_no_photos(
    hass: HomeAssistant,
    hass_storage: dict[str, Any],
    init_integration: MockConfigEntry,
    photo_directory: Path,
    png_bytes: bytes,
    freezer: FrozenDateTimeFactory,
) -> None:
    """When the catalogue starts empty because its file is gone, the Photos stay for when it is restored."""
    data = init_integration.runtime_data
    photo_id = await data.photos.async_add(png_bytes)
    data.catalogue.add_photo(photo_id)
    data.catalogue.update_item(next(iter(data.catalogue.items)), {"photo": photo_id})
    assert await hass.config_entries.async_unload(init_integration.entry_id)
    del hass_storage[STORAGE_KEY]

    assert await hass.config_entries.async_setup(init_integration.entry_id)
    assert not init_integration.runtime_data.catalogue.items
    assert await hass.config_entries.async_reload(init_integration.entry_id)
    for _ in range(3):
        freezer.tick(timedelta(days=1))
        async_fire_time_changed(hass)
        await hass.async_block_till_done(wait_background_tasks=True)

    assert (photo_directory / f"{photo_id}.jpg").is_file()


async def test_abandoned_upload_is_deleted(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    photo_directory: Path,
    png_bytes: bytes,
    freezer: FrozenDateTimeFactory,
) -> None:
    """A Photo never put on an Item goes after a day, with no other change needed to set that off."""
    data = init_integration.runtime_data
    photo_id = await data.photos.async_add(png_bytes)
    data.catalogue.add_photo(photo_id)

    freezer.tick(timedelta(hours=25))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)

    assert not (photo_directory / f"{photo_id}.jpg").exists()


async def test_owner_follows_a_renamed_person(
    hass: HomeAssistant, entity_registry: er.EntityRegistry, init_integration: MockConfigEntry
) -> None:
    """Changing a person's entity ID changes the Owner of their Items with it."""
    catalogue = init_integration.runtime_data.catalogue
    item_id = next(iter(catalogue.items))
    person = entity_registry.async_get_or_create("person", "person", "1", suggested_object_id="alex")
    catalogue.update_item(item_id, {"owner": person.entity_id})

    entity_registry.async_update_entity(person.entity_id, new_entity_id="person.alexander")
    await hass.async_block_till_done()

    assert catalogue.items[item_id].owner == "person.alexander"


async def test_entities_of_records_gone_since_the_last_run_are_removed(
    hass: HomeAssistant, entity_registry: er.EntityRegistry, init_integration: MockConfigEntry
) -> None:
    """A registry entry whose Item or Location no longer exists at startup goes; the others stay."""
    before = {
        entry.entity_id for entry in er.async_entries_for_config_entry(entity_registry, init_integration.entry_id)
    }
    assert await hass.config_entries.async_unload(init_integration.entry_id)
    for domain in ("select", "sensor"):
        entity_registry.async_get_or_create(domain, DOMAIN, "gone", config_entry=init_integration)

    assert await hass.config_entries.async_setup(init_integration.entry_id)
    await hass.async_block_till_done()

    after = {entry.entity_id for entry in er.async_entries_for_config_entry(entity_registry, init_integration.entry_id)}
    assert after == before
