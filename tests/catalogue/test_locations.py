"""Tests for Locations: unique names, a fixed set of kinds, and no deleting one that holds Items."""

from collections.abc import Callable
from typing import Any
from unittest.mock import MagicMock

import pytest

from custom_components.wardrobe.catalogue import (
    Location,
    LocationKind,
    WardrobeCatalogue,
    WardrobeInUseError,
    WardrobeInvalidValueError,
    WardrobeNameTakenError,
    WardrobeNotFoundError,
)

pytestmark = pytest.mark.unit


def test_add_location_trims_and_saves(catalogue: WardrobeCatalogue, store: MagicMock) -> None:
    """A new Location gets its kind and is saved."""
    location = catalogue.add_location("  Hall drawer ", "drawer", area_id="hall")

    assert location.name == "Hall drawer"
    assert location.kind is LocationKind.DRAWER
    assert location.area_id == "hall"
    assert catalogue.locations[location.id] == location
    store.async_schedule_save.assert_called_once()


def test_location_names_are_unique_ignoring_case(catalogue: WardrobeCatalogue, wardrobe: Location) -> None:
    """Location names are a select entity's options, so no two may match."""
    with pytest.raises(WardrobeNameTakenError):
        catalogue.add_location("BEDROOM WARDROBE", "shelf")


@pytest.mark.parametrize(("name", "kind"), [("", "wardrobe"), ("   ", "wardrobe"), ("Box", "cupboard")])
def test_invalid_location_is_refused(catalogue: WardrobeCatalogue, name: str, kind: str) -> None:
    """An empty name or a kind outside the fixed list is refused."""
    with pytest.raises(WardrobeInvalidValueError):
        catalogue.add_location(name, kind)


def test_update_location(catalogue: WardrobeCatalogue, wardrobe: Location, laundry: Location) -> None:
    """A Location can keep its own name, but not take another's; an empty area clears it."""
    updated = catalogue.update_location(wardrobe.id, {"name": "bedroom wardrobe", "kind": "shelf", "area_id": ""})

    assert updated.name == "bedroom wardrobe"
    assert updated.kind is LocationKind.SHELF
    assert updated.area_id is None

    with pytest.raises(WardrobeNameTakenError):
        catalogue.update_location(wardrobe.id, {"name": "Laundry"})
    with pytest.raises(WardrobeInvalidValueError):
        catalogue.update_location(wardrobe.id, {"colour": "red"})


def test_delete_location_holding_items_is_refused(
    catalogue: WardrobeCatalogue, wardrobe: Location, laundry: Location, shirt_fields: Callable[..., dict[str, Any]]
) -> None:
    """Deleting a Location that still holds Items is refused and says how many; an empty one goes."""
    catalogue.add_item(wardrobe.id, shirt_fields(catalogue))
    catalogue.add_item(wardrobe.id, shirt_fields(catalogue))

    with pytest.raises(WardrobeInUseError) as error:
        catalogue.delete_location(wardrobe.id)
    assert error.value.placeholders["count"] == "2"

    catalogue.delete_location(laundry.id)
    assert laundry.id not in catalogue.locations

    with pytest.raises(WardrobeNotFoundError):
        catalogue.delete_location(laundry.id)


def test_location_named(catalogue: WardrobeCatalogue, wardrobe: Location) -> None:
    """A Location is found by name, ignoring case and surrounding spaces."""
    assert catalogue.location_named(" bedroom WARDROBE ") == wardrobe
    assert catalogue.location_named("Attic") is None
