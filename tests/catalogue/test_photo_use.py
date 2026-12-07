"""Tests for which Photos the catalogue accepts on an Item, and which it gives up for deletion."""

from collections.abc import Callable
from datetime import timedelta
from typing import Any

from freezegun.api import FrozenDateTimeFactory
import pytest

from custom_components.wardrobe.catalogue import Location, WardrobeCatalogue, WardrobeInvalidValueError
from custom_components.wardrobe.catalogue.catalogue import UNUSED_PHOTO_LIFETIME

PHOTO = "01ARZ3NDEKTSV4RRFFQ69G5FAV"
ALMOST = UNUSED_PHOTO_LIFETIME - timedelta(minutes=1)
A_WHILE = timedelta(minutes=2)


def test_photo_expires_a_day_after_it_was_last_used(
    catalogue: WardrobeCatalogue,
    wardrobe: Location,
    shirt_fields: Callable[..., dict[str, Any]],
    freezer: FrozenDateTimeFactory,
) -> None:
    """The time counts from when the last Item let go of the Photo, not from its upload."""
    catalogue.add_photo(PHOTO)
    first = catalogue.add_item(wardrobe.id, shirt_fields(catalogue, photo=PHOTO))
    second = catalogue.add_item(wardrobe.id, shirt_fields(catalogue, photo=PHOTO))
    catalogue.update_item(first.id, {"photo": None})
    freezer.tick(UNUSED_PHOTO_LIFETIME * 10)
    assert catalogue.take_expired_photos() == set()

    catalogue.delete_item(second.id)
    freezer.tick(ALMOST)
    assert catalogue.take_expired_photos() == set()

    freezer.tick(A_WHILE)
    assert catalogue.take_expired_photos() == {PHOTO}
    assert catalogue.take_expired_photos() == set()


def test_photo_put_back_in_time_is_kept(
    catalogue: WardrobeCatalogue,
    wardrobe: Location,
    shirt_fields: Callable[..., dict[str, Any]],
    freezer: FrozenDateTimeFactory,
) -> None:
    """Putting a removed Photo back on an Item stops the clock."""
    catalogue.add_photo(PHOTO)
    item = catalogue.add_item(wardrobe.id, shirt_fields(catalogue, photo=PHOTO))
    catalogue.update_item(item.id, {"photo": None})
    freezer.tick(ALMOST)
    catalogue.update_item(item.id, {"photo": PHOTO})

    freezer.tick(UNUSED_PHOTO_LIFETIME * 2)

    assert catalogue.take_expired_photos() == set()


def test_expired_photo_is_refused_on_an_item(
    catalogue: WardrobeCatalogue,
    wardrobe: Location,
    shirt_fields: Callable[..., dict[str, Any]],
    freezer: FrozenDateTimeFactory,
) -> None:
    """Saving a dialog left open for days does not leave an Item with a picture that is gone."""
    catalogue.add_photo(PHOTO)
    freezer.tick(UNUSED_PHOTO_LIFETIME + A_WHILE)
    catalogue.take_expired_photos()

    with pytest.raises(WardrobeInvalidValueError):
        catalogue.add_item(wardrobe.id, shirt_fields(catalogue, photo=PHOTO))


@pytest.mark.parametrize(
    "changes",
    [{"accent_colours": 5}, {"accent_colours": "navy"}, {"type_id": ["x"]}, {"main_colour": ["navy"]}, {"owner": 1}],
)
def test_value_of_the_wrong_kind_is_refused(
    catalogue: WardrobeCatalogue,
    wardrobe: Location,
    shirt_fields: Callable[..., dict[str, Any]],
    changes: dict[str, Any],
) -> None:
    """A value that is not even the right kind of thing is a refusal, not a crash."""
    item = catalogue.add_item(wardrobe.id, shirt_fields(catalogue))

    with pytest.raises(WardrobeInvalidValueError):
        catalogue.update_item(item.id, changes)
    with pytest.raises(WardrobeInvalidValueError):
        catalogue.update_location(wardrobe.id, {"area_id": ["bedroom"]})
