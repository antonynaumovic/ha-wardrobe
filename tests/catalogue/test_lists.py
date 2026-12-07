"""Tests for the editable lists: unique names, Subtypes under Types, and no deleting an entry Items use."""

from collections.abc import Callable
from typing import Any

import pytest

from custom_components.wardrobe.catalogue import (
    ListEntry,
    ListKind,
    Location,
    WardrobeCatalogue,
    WardrobeInUseError,
    WardrobeInvalidValueError,
    WardrobeNameTakenError,
)

pytestmark = pytest.mark.unit


def test_starts_with_the_default_lists(
    catalogue: WardrobeCatalogue, entry_named: Callable[[WardrobeCatalogue, ListKind, str], ListEntry]
) -> None:
    """A new catalogue has Types, Subtypes under them, Patterns, Fits and Materials, and no Brands."""
    shirt = entry_named(catalogue, ListKind.TYPE, "Shirt")

    assert entry_named(catalogue, ListKind.SUBTYPE, "Oxford").parent_id == shirt.id
    assert entry_named(catalogue, ListKind.FIT, "Oversized")
    assert entry_named(catalogue, ListKind.PATTERN, "Striped")
    assert entry_named(catalogue, ListKind.MATERIAL, "Cotton")
    assert not catalogue.list_entries(ListKind.BRAND)


def test_subtype_needs_a_type(
    catalogue: WardrobeCatalogue, entry_named: Callable[[WardrobeCatalogue, ListKind, str], ListEntry]
) -> None:
    """A Subtype names its Type; nothing else takes one."""
    shirt = entry_named(catalogue, ListKind.TYPE, "Shirt")

    with pytest.raises(WardrobeInvalidValueError):
        catalogue.add_list_entry(ListKind.SUBTYPE, "Linen")
    with pytest.raises(WardrobeInvalidValueError):
        catalogue.add_list_entry(ListKind.PATTERN, "Paisley", shirt.id)

    linen = catalogue.add_list_entry(ListKind.SUBTYPE, " Linen ", shirt.id)

    assert linen.name == "Linen"
    assert linen.parent_id == shirt.id


def test_names_are_unique_within_a_list(
    catalogue: WardrobeCatalogue, entry_named: Callable[[WardrobeCatalogue, ListKind, str], ListEntry]
) -> None:
    """Two Types cannot share a name, but two Types can each have a Subtype of the same name."""
    with pytest.raises(WardrobeNameTakenError):
        catalogue.add_list_entry(ListKind.TYPE, "shirt")

    jumper = entry_named(catalogue, ListKind.TYPE, "Jumper")
    assert catalogue.add_list_entry(ListKind.SUBTYPE, "Vest", jumper.id).parent_id == jumper.id

    with pytest.raises(WardrobeNameTakenError):
        catalogue.rename_list_entry(ListKind.FIT, entry_named(catalogue, ListKind.FIT, "Slim").id, "skinny")


def test_delete_entry_in_use_is_refused(
    catalogue: WardrobeCatalogue,
    wardrobe: Location,
    entry_named: Callable[[WardrobeCatalogue, ListKind, str], ListEntry],
    shirt_fields: Callable[..., dict[str, Any]],
) -> None:
    """A Pattern that Items use cannot be deleted; an unused one can."""
    catalogue.add_item(wardrobe.id, shirt_fields(catalogue))
    striped = entry_named(catalogue, ListKind.PATTERN, "Striped")

    with pytest.raises(WardrobeInUseError):
        catalogue.delete_list_entry(ListKind.PATTERN, striped.id)

    floral = entry_named(catalogue, ListKind.PATTERN, "Floral")
    catalogue.delete_list_entry(ListKind.PATTERN, floral.id)
    assert floral.id not in catalogue.list_entries(ListKind.PATTERN)


def test_deleting_a_type_deletes_its_subtypes(
    catalogue: WardrobeCatalogue, entry_named: Callable[[WardrobeCatalogue, ListKind, str], ListEntry]
) -> None:
    """An unused Type takes its Subtypes with it."""
    coat = entry_named(catalogue, ListKind.TYPE, "Coat")

    catalogue.delete_list_entry(ListKind.TYPE, coat.id)

    assert all(entry.parent_id != coat.id for entry in catalogue.list_entries(ListKind.SUBTYPE).values())


def test_merge_pattern(
    catalogue: WardrobeCatalogue,
    wardrobe: Location,
    entry_named: Callable[[WardrobeCatalogue, ListKind, str], ListEntry],
    shirt_fields: Callable[..., dict[str, Any]],
) -> None:
    """Merging replaces the entry on every Item and removes it."""
    item = catalogue.add_item(wardrobe.id, shirt_fields(catalogue))
    striped = entry_named(catalogue, ListKind.PATTERN, "Striped")
    checked = entry_named(catalogue, ListKind.PATTERN, "Checked")

    assert catalogue.merge_list_entry(ListKind.PATTERN, striped.id, checked.id) == 1

    assert catalogue.items[item.id].pattern_id == checked.id
    assert striped.id not in catalogue.list_entries(ListKind.PATTERN)
    with pytest.raises(WardrobeInvalidValueError):
        catalogue.merge_list_entry(ListKind.PATTERN, checked.id, checked.id)


def test_merge_subtype_into_another_type(
    catalogue: WardrobeCatalogue,
    wardrobe: Location,
    entry_named: Callable[[WardrobeCatalogue, ListKind, str], ListEntry],
    shirt_fields: Callable[..., dict[str, Any]],
) -> None:
    """An Item whose Subtype moves to another Type moves with it."""
    item = catalogue.add_item(wardrobe.id, shirt_fields(catalogue))
    oxford = entry_named(catalogue, ListKind.SUBTYPE, "Oxford")
    cardigan = entry_named(catalogue, ListKind.SUBTYPE, "Cardigan")

    catalogue.merge_list_entry(ListKind.SUBTYPE, oxford.id, cardigan.id)

    assert catalogue.items[item.id].subtype_id == cardigan.id
    assert catalogue.items[item.id].type_id == cardigan.parent_id


def test_merge_type_carries_its_subtypes(
    catalogue: WardrobeCatalogue,
    wardrobe: Location,
    entry_named: Callable[[WardrobeCatalogue, ListKind, str], ListEntry],
    shirt_fields: Callable[..., dict[str, Any]],
) -> None:
    """Merging Shirt into T-shirt moves Shirt's Subtypes over, and merges a Subtype whose name clashes."""
    shirt = entry_named(catalogue, ListKind.TYPE, "Shirt")
    t_shirt = entry_named(catalogue, ListKind.TYPE, "T-shirt")
    shirt_vest = catalogue.add_list_entry(ListKind.SUBTYPE, "Vest", shirt.id)
    t_shirt_vest = next(
        entry
        for entry in catalogue.list_entries(ListKind.SUBTYPE).values()
        if entry.name == "Vest" and entry.parent_id == t_shirt.id
    )
    oxford_item = catalogue.add_item(wardrobe.id, shirt_fields(catalogue))
    vest_item = catalogue.add_item(wardrobe.id, shirt_fields(catalogue, subtype_id=shirt_vest.id))

    assert catalogue.merge_list_entry(ListKind.TYPE, shirt.id, t_shirt.id) == 2

    oxford = entry_named(catalogue, ListKind.SUBTYPE, "Oxford")
    assert oxford.parent_id == t_shirt.id
    assert catalogue.items[oxford_item.id].type_id == t_shirt.id
    assert catalogue.items[vest_item.id].subtype_id == t_shirt_vest.id
    assert shirt_vest.id not in catalogue.list_entries(ListKind.SUBTYPE)


def test_merge_brand(
    catalogue: WardrobeCatalogue,
    wardrobe: Location,
    shirt_fields: Callable[..., dict[str, Any]],
) -> None:
    """Merging a misspelt Brand into the right one moves its Items over and removes it."""
    misspelt = catalogue.add_list_entry(ListKind.BRAND, "Uniqulo")
    right = catalogue.add_list_entry(ListKind.BRAND, "Uniqlo")
    item = catalogue.add_item(wardrobe.id, shirt_fields(catalogue, brand_id=misspelt.id))

    assert catalogue.merge_list_entry(ListKind.BRAND, misspelt.id, right.id) == 1

    assert catalogue.items[item.id].brand_id == right.id
    assert misspelt.id not in catalogue.list_entries(ListKind.BRAND)


def test_default_names_are_unique(catalogue: WardrobeCatalogue) -> None:
    """No list starts with two entries of the same name, Subtypes counted per Type."""
    for kind in ListKind:
        names = [(entry.parent_id, entry.name.casefold()) for entry in catalogue.list_entries(kind).values()]
        assert len(names) == len(set(names)), kind
