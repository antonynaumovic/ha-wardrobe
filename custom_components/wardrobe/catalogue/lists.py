"""The editable lists — Types, Subtypes, Patterns, Fits, Materials, Brands — and the rules for changing them while Items use them."""

from collections.abc import Mapping
import dataclasses

from homeassistant.core import callback
from homeassistant.util.ulid import ulid_now

from .errors import WardrobeInUseError, WardrobeInvalidValueError, WardrobeNameTakenError, WardrobeNotFoundError
from .models import Item, ListEntry, ListKind


class WardrobeLists:
    """The list half of the catalogue. Every change here keeps the Items that use an entry consistent."""

    def __init__(self) -> None:
        """Start with empty lists and no Items."""
        self._lists: dict[ListKind, dict[str, ListEntry]] = {kind: {} for kind in ListKind}
        self._items: dict[str, Item] = {}

    def _async_changed(self) -> None:
        """Save and notify; the catalogue provides it."""
        raise NotImplementedError

    def list_entries(self, kind: ListKind) -> Mapping[str, ListEntry]:
        """
        Return one list.

        Returns:
            Its entries, by id.

        """
        return self._lists[kind]

    def _entry(self, kind: ListKind, entry_id: str) -> ListEntry:
        if (entry := self._lists[kind].get(entry_id)) is None:
            raise WardrobeNotFoundError(kind.value, entry_id)
        return entry

    def _items_using(self, kind: ListKind, entry_id: str) -> list[Item]:
        return [item for item in self._items.values() if item.list_entry_id(kind) == entry_id]

    def _sibling_named(self, kind: ListKind, name: str, parent_id: str | None) -> ListEntry | None:
        """Find the entry with this name among the ones a new or renamed entry must not clash with."""
        wanted = name.casefold()
        return next(
            (
                entry
                for entry in self._lists[kind].values()
                if entry.name.casefold() == wanted and (kind is not ListKind.SUBTYPE or entry.parent_id == parent_id)
            ),
            None,
        )

    def _name_free(self, kind: ListKind, name: str, parent_id: str | None, entry_id: str | None = None) -> None:
        if (other := self._sibling_named(kind, name, parent_id)) is not None and other.id != entry_id:
            raise WardrobeNameTakenError(name)

    @staticmethod
    def _clean_name(name: object) -> str:
        if not isinstance(name, str) or not name.strip():
            raise WardrobeInvalidValueError("name", name)
        return name.strip()

    @callback
    def add_list_entry(self, kind: ListKind, name: str, parent_id: str | None = None) -> ListEntry:
        """
        Add an entry to a list. A Subtype needs the Type it belongs to; no other entry takes one.

        Returns:
            The new entry.

        Raises:
            WardrobeInvalidValueError: If a Subtype has no Type, or another entry has one.

        """
        name = self._clean_name(name)
        if kind is ListKind.SUBTYPE:
            if not parent_id:
                raise WardrobeInvalidValueError("parent_id", parent_id)
            self._entry(ListKind.TYPE, parent_id)
        elif parent_id:
            raise WardrobeInvalidValueError("parent_id", parent_id)
        self._name_free(kind, name, parent_id)
        entry = ListEntry(id=ulid_now(), name=name, parent_id=parent_id or None)
        self._lists[kind][entry.id] = entry
        self._async_changed()
        return entry

    @callback
    def rename_list_entry(self, kind: ListKind, entry_id: str, name: str) -> ListEntry:
        """
        Rename an entry. Every Item using it shows the new name.

        Returns:
            The renamed entry.

        """
        entry = self._entry(kind, entry_id)
        name = self._clean_name(name)
        self._name_free(kind, name, entry.parent_id, entry_id)
        entry = dataclasses.replace(entry, name=name)
        self._lists[kind][entry_id] = entry
        self._async_changed()
        return entry

    @callback
    def delete_list_entry(self, kind: ListKind, entry_id: str) -> None:
        """
        Delete an entry no Item uses. Deleting a Type deletes its Subtypes with it.

        Raises:
            WardrobeInUseError: If Items still use it; merging it into another entry is the way out.

        """
        entry = self._entry(kind, entry_id)
        if count := len(self._items_using(kind, entry_id)):
            raise WardrobeInUseError(entry.name, count)
        del self._lists[kind][entry_id]
        if kind is ListKind.TYPE:
            for subtype in [s for s in self._lists[ListKind.SUBTYPE].values() if s.parent_id == entry_id]:
                del self._lists[ListKind.SUBTYPE][subtype.id]
        self._async_changed()

    @callback
    def merge_list_entry(self, kind: ListKind, source_id: str, target_id: str) -> int:
        """
        Replace one entry with another on every Item, then delete it.

        Merging Types carries the source's Subtypes over to the target, merging those whose names clash. Merging a
        Subtype into one of another Type moves its Items to that Type as well.

        Returns:
            How many Items changed.

        Raises:
            WardrobeInvalidValueError: If an entry would be merged into itself.

        """
        self._entry(kind, source_id)
        target = self._entry(kind, target_id)
        if source_id == target_id:
            raise WardrobeInvalidValueError("target_id", target_id)

        changed = self._replace_on_items(kind, source_id, target)
        del self._lists[kind][source_id]

        if kind is ListKind.TYPE:
            for subtype in [s for s in self._lists[ListKind.SUBTYPE].values() if s.parent_id == source_id]:
                clash = self._sibling_named(ListKind.SUBTYPE, subtype.name, target_id)
                if clash is None:
                    self._lists[ListKind.SUBTYPE][subtype.id] = dataclasses.replace(subtype, parent_id=target_id)
                else:
                    self._replace_on_items(ListKind.SUBTYPE, subtype.id, clash)
                    del self._lists[ListKind.SUBTYPE][subtype.id]

        self._async_changed()
        return changed

    def _replace_on_items(self, kind: ListKind, source_id: str, target: ListEntry) -> int:
        """Point every Item using `source_id` at `target`; a Subtype brings its Type along."""
        using = self._items_using(kind, source_id)
        for item in using:
            values: dict[str, str | None] = {f"{kind.value}_id": target.id}
            if kind is ListKind.SUBTYPE:
                values["type_id"] = target.parent_id
            self._items[item.id] = dataclasses.replace(item, **values)
        return len(using)
