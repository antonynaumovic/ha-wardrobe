"""Tests that the catalogue comes back from storage exactly as it was saved."""

from collections.abc import Callable
from datetime import timedelta
from typing import Any

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant.common import async_fire_time_changed

from custom_components.wardrobe.catalogue import WardrobeCatalogue, WardrobeCatalogueStore
from custom_components.wardrobe.catalogue.models import ListKind
from custom_components.wardrobe.catalogue.store import STORAGE_KEY
from homeassistant.core import HomeAssistant


async def test_catalogue_survives_a_restart(
    hass: HomeAssistant,
    hass_storage: dict[str, Any],
    freezer: FrozenDateTimeFactory,
    shirt_fields: Callable[..., dict[str, Any]],
) -> None:
    """What one catalogue saves, the next one loads unchanged."""
    first = WardrobeCatalogue(WardrobeCatalogueStore(hass))
    await first.async_load()
    location = first.add_location("Wardrobe", "wardrobe", area_id="bedroom")
    first.add_photo("01ARZ3NDEKTSV4RRFFQ69G5FAV")
    first.add_item(location.id, shirt_fields(first, owner="person_1", accent_colours=["white"], size="L"))
    first.retire_item(first.add_item(location.id, shirt_fields(first)).id)

    freezer.tick(timedelta(seconds=5))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert STORAGE_KEY in hass_storage

    second = WardrobeCatalogue(WardrobeCatalogueStore(hass))
    await second.async_load()

    assert second.as_dict() == first.as_dict()


@pytest.mark.parametrize("stored", [None, {}])
async def test_empty_storage_starts_with_the_defaults(
    hass: HomeAssistant,
    hass_storage: dict[str, Any],
    stored: dict[str, Any] | None,
) -> None:
    """With nothing stored, the catalogue starts with the default lists and no Items or Locations."""
    if stored is not None:
        hass_storage[STORAGE_KEY] = {"version": 1, "minor_version": 1, "key": STORAGE_KEY, "data": stored}

    catalogue = WardrobeCatalogue(WardrobeCatalogueStore(hass))
    await catalogue.async_load()

    data = catalogue.as_dict()
    assert data["locations"] == []
    assert data["items"] == []
    assert data["lists"]["type"]


async def test_lists_missing_from_storage_start_with_their_defaults(
    hass: HomeAssistant,
    hass_storage: dict[str, Any],
) -> None:
    """A catalogue saved before a list existed gains that list's defaults, and keeps the lists it had."""
    stored_lists = {
        "type": [{"id": "shirt", "name": "Shirt", "parent_id": None}],
        "subtype": [],
        "pattern": [],
        "fit": [],
    }
    hass_storage[STORAGE_KEY] = {
        "version": 1,
        "minor_version": 1,
        "key": STORAGE_KEY,
        "data": {"locations": [], "items": [], "lists": stored_lists},
    }

    catalogue = WardrobeCatalogue(WardrobeCatalogueStore(hass))
    await catalogue.async_load()

    assert [entry.name for entry in catalogue.list_entries(ListKind.TYPE).values()] == ["Shirt"]
    assert not catalogue.list_entries(ListKind.PATTERN)
    assert "Cotton" in {entry.name for entry in catalogue.list_entries(ListKind.MATERIAL).values()}
    assert not catalogue.list_entries(ListKind.BRAND)
