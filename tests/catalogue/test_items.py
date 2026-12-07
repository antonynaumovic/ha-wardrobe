"""Tests for Items: their fields and generated name, Moves, Retiring and deleting."""

from collections.abc import Callable
from datetime import timedelta
from typing import Any
from unittest.mock import MagicMock

from freezegun.api import FrozenDateTimeFactory
import pytest

from custom_components.wardrobe.catalogue import (
    Colour,
    ListEntry,
    ListKind,
    Location,
    WardrobeCatalogue,
    WardrobeInvalidValueError,
    WardrobeItemRetiredError,
    WardrobeNotFoundError,
)
from homeassistant.util import dt as dt_util

pytestmark = pytest.mark.unit


def test_add_item_builds_a_name(
    catalogue: WardrobeCatalogue, wardrobe: Location, shirt_fields: Callable[..., dict[str, Any]]
) -> None:
    """Without a typed name, the Item is named after its colour, Pattern and Subtype."""
    item = catalogue.add_item(wardrobe.id, shirt_fields(catalogue, size=" M ", accent_colours=["white", "white"]))

    assert catalogue.item_name(item) == "Navy striped Oxford"
    assert item.location_id == wardrobe.id
    assert item.size == "M"
    assert item.accent_colours == (Colour.WHITE,)
    assert not item.retired


def test_generated_name_falls_back_to_the_type(
    catalogue: WardrobeCatalogue,
    wardrobe: Location,
    entry_named: Callable[[WardrobeCatalogue, ListKind, str], ListEntry],
) -> None:
    """With no Pattern and no Subtype, the Type completes the name."""
    item = catalogue.add_item(
        wardrobe.id,
        {"type_id": entry_named(catalogue, ListKind.TYPE, "T-shirt").id, "main_colour": "light_blue"},
    )

    assert catalogue.item_name(item) == "Light blue T-shirt"


def test_typed_name_wins(
    catalogue: WardrobeCatalogue, wardrobe: Location, shirt_fields: Callable[..., dict[str, Any]]
) -> None:
    """A typed name is shown as typed."""
    item = catalogue.add_item(wardrobe.id, shirt_fields(catalogue, name="Grandad's shirt"))

    assert catalogue.item_name(item) == "Grandad's shirt"


@pytest.mark.parametrize(
    "fields",
    [
        {"type_id": "missing", "main_colour": "navy"},
        {"type_id": None, "main_colour": "navy"},
        {"main_colour": "mauve"},
        {"main_colour": "navy", "accent_colours": ["sparkly"]},
        {"main_colour": "navy", "pattern_id": "missing"},
        {"main_colour": "navy", "material_id": "missing"},
        {"main_colour": "navy", "brand_id": "missing"},
        {"main_colour": "navy", "colour_name": "navy"},
    ],
)
def test_invalid_item_is_refused(
    catalogue: WardrobeCatalogue,
    wardrobe: Location,
    fields: dict[str, object],
    entry_named: Callable[[WardrobeCatalogue, ListKind, str], ListEntry],
) -> None:
    """A missing Type or colour, a colour outside the palette, an unknown entry or field are refused."""
    fields = {"type_id": entry_named(catalogue, ListKind.TYPE, "Shirt").id, **fields}

    with pytest.raises((WardrobeInvalidValueError, WardrobeNotFoundError)):
        catalogue.add_item(wardrobe.id, fields)
    assert not catalogue.items


def test_subtype_must_belong_to_the_type(
    catalogue: WardrobeCatalogue,
    wardrobe: Location,
    entry_named: Callable[[WardrobeCatalogue, ListKind, str], ListEntry],
    shirt_fields: Callable[..., dict[str, Any]],
) -> None:
    """Boots are not a kind of shirt."""
    with pytest.raises(WardrobeInvalidValueError):
        catalogue.add_item(
            wardrobe.id,
            shirt_fields(catalogue, subtype_id=entry_named(catalogue, ListKind.SUBTYPE, "Boots").id),
        )


def test_changing_the_type_drops_a_subtype_that_no_longer_fits(
    catalogue: WardrobeCatalogue,
    wardrobe: Location,
    entry_named: Callable[[WardrobeCatalogue, ListKind, str], ListEntry],
    shirt_fields: Callable[..., dict[str, Any]],
) -> None:
    """A shirt turned into a jumper is no longer an Oxford."""
    item = catalogue.add_item(wardrobe.id, shirt_fields(catalogue))

    item = catalogue.update_item(item.id, {"type_id": entry_named(catalogue, ListKind.TYPE, "Jumper").id})

    assert item.subtype_id is None
    assert catalogue.item_name(item) == "Navy striped Jumper"


def test_move_item(
    catalogue: WardrobeCatalogue,
    store: MagicMock,
    wardrobe: Location,
    laundry: Location,
    freezer: FrozenDateTimeFactory,
    shirt_fields: Callable[..., dict[str, Any]],
) -> None:
    """A Move changes the Location and the last-Moved time; moving to the same place changes nothing."""
    item = catalogue.add_item(wardrobe.id, shirt_fields(catalogue))
    freezer.tick(timedelta(days=3))

    moved = catalogue.move_item(item.id, laundry.id)

    assert moved.location_id == laundry.id
    assert moved.last_moved == dt_util.utcnow()

    store.async_schedule_save.reset_mock()
    assert catalogue.move_item(item.id, laundry.id) == moved
    store.async_schedule_save.assert_not_called()


def test_move_all(
    catalogue: WardrobeCatalogue, wardrobe: Location, laundry: Location, shirt_fields: Callable[..., dict[str, Any]]
) -> None:
    """Every Item in the laundry goes back to the wardrobe at once."""
    for _ in range(3):
        catalogue.add_item(laundry.id, shirt_fields(catalogue))

    assert catalogue.move_all(laundry.id, wardrobe.id) == 3
    assert len(catalogue.items_at(wardrobe.id)) == 3
    assert catalogue.items_at(laundry.id) == []
    assert catalogue.move_all(laundry.id, laundry.id) == 0


def test_retire_and_bring_back(
    catalogue: WardrobeCatalogue, wardrobe: Location, laundry: Location, shirt_fields: Callable[..., dict[str, Any]]
) -> None:
    """A Retired Item stays on record without a Location, cannot be Moved, and can come back."""
    item = catalogue.add_item(wardrobe.id, shirt_fields(catalogue))

    retired = catalogue.retire_item(item.id)

    assert retired.retired
    assert retired.location_id is None
    assert catalogue.items_at(wardrobe.id) == []
    with pytest.raises(WardrobeItemRetiredError):
        catalogue.move_item(item.id, laundry.id)

    back = catalogue.unretire_item(item.id, laundry.id)

    assert back.location_id == laundry.id
    assert back.id == item.id


def test_delete_item(
    catalogue: WardrobeCatalogue, wardrobe: Location, shirt_fields: Callable[..., dict[str, Any]]
) -> None:
    """An Item added by mistake can be deleted for good."""
    item = catalogue.add_item(wardrobe.id, shirt_fields(catalogue))

    catalogue.delete_item(item.id)

    assert item.id not in catalogue.items
    with pytest.raises(WardrobeNotFoundError):
        catalogue.delete_item(item.id)


def test_listeners_hear_every_change(
    catalogue: WardrobeCatalogue, wardrobe: Location, shirt_fields: Callable[..., dict[str, Any]]
) -> None:
    """A listener is called on a change, and not after it was removed."""
    listener = MagicMock()
    remove = catalogue.async_add_listener(listener)

    catalogue.add_item(wardrobe.id, shirt_fields(catalogue))
    remove()
    catalogue.add_item(wardrobe.id, shirt_fields(catalogue))

    listener.assert_called_once_with()
