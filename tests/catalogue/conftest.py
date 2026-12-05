"""Fixtures for the catalogue tests: a catalogue on a fake store, started with the default lists."""

from collections.abc import Callable
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest

from custom_components.wardrobe.catalogue import (
    ListEntry,
    ListKind,
    Location,
    WardrobeCatalogue,
    WardrobeCatalogueStore,
)


@pytest.fixture
def store() -> MagicMock:
    """Return a store that holds nothing yet and records every save."""
    fake = MagicMock(spec=WardrobeCatalogueStore)
    fake.async_load = AsyncMock(return_value={})
    return fake


@pytest.fixture
async def catalogue(store: MagicMock) -> WardrobeCatalogue:
    """
    Return a freshly loaded catalogue.

    Returns:
        A catalogue with the default lists and nothing else.

    """
    new = WardrobeCatalogue(store)
    await new.async_load()
    store.async_schedule_save.reset_mock()
    return new


@pytest.fixture
def wardrobe(catalogue: WardrobeCatalogue) -> Location:
    """Return a Location of kind wardrobe."""
    return catalogue.add_location("Bedroom wardrobe", "wardrobe")


@pytest.fixture
def laundry(catalogue: WardrobeCatalogue) -> Location:
    """Return a Location of kind laundry."""
    return catalogue.add_location("Laundry", "laundry")


def _entry_named(catalogue: WardrobeCatalogue, kind: ListKind, name: str) -> ListEntry:
    """
    Return the list entry with this name.

    Returns:
        The entry.

    """
    return next(entry for entry in catalogue.list_entries(kind).values() if entry.name == name)


def _shirt_fields(catalogue: WardrobeCatalogue, **overrides: Any) -> dict[str, Any]:
    """
    Return the fields of a navy striped Oxford shirt.

    Returns:
        Fields for add_item.

    """
    return {
        "type_id": _entry_named(catalogue, ListKind.TYPE, "Shirt").id,
        "subtype_id": _entry_named(catalogue, ListKind.SUBTYPE, "Oxford").id,
        "pattern_id": _entry_named(catalogue, ListKind.PATTERN, "Striped").id,
        "main_colour": "navy",
        **overrides,
    }


@pytest.fixture
def entry_named() -> Callable[[WardrobeCatalogue, ListKind, str], ListEntry]:
    """Return a lookup of a list entry by its name."""
    return _entry_named


@pytest.fixture
def shirt_fields() -> Callable[..., dict[str, Any]]:
    """Return a builder of the fields of a navy striped Oxford shirt."""
    return _shirt_fields
