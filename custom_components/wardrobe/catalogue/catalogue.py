"""The catalogue: every Item, Location and editable list, and the rules that hold between them."""

from collections.abc import Callable, Iterable, Mapping
import dataclasses
from datetime import datetime, timedelta
from typing import Any

from homeassistant.core import callback
from homeassistant.util import dt as dt_util
from homeassistant.util.ulid import ulid_now

from .defaults import build_default_lists
from .errors import (
    WardrobeInUseError,
    WardrobeInvalidValueError,
    WardrobeItemRetiredError,
    WardrobeNameTakenError,
    WardrobeNotFoundError,
)
from .lists import WardrobeLists
from .models import Colour, Item, ListEntry, ListKind, Location, LocationKind
from .naming import item_name
from .store import WardrobeCatalogueStore

ITEM_FIELDS = frozenset(
    {
        "accent_colours",
        "brand_id",
        "fit_id",
        "main_colour",
        "material_id",
        "name",
        "owner",
        "pattern_id",
        "photo",
        "size",
        "subtype_id",
        "type_id",
    }
)
LOCATION_FIELDS = frozenset({"area_id", "kind", "name"})
# Long enough for a dialog left open with a fresh upload in it, and for an Item's old Photo to be put back.
UNUSED_PHOTO_LIFETIME = timedelta(days=1)


def _optional_text(field: str, value: object) -> str | None:
    """
    Return optional text without surrounding whitespace, or None when it is empty.

    Raises:
        WardrobeInvalidValueError: If it is neither text nor None.

    """
    if value is None:
        return None
    if not isinstance(value, str):
        raise WardrobeInvalidValueError(field, value)
    return value.strip() or None


def _colour(field: str, value: object) -> Colour:
    """
    Return the palette colour a value names.

    Raises:
        WardrobeInvalidValueError: If the value is not in the palette.

    """
    try:
        return Colour(value)
    except ValueError as exception:
        raise WardrobeInvalidValueError(field, value) from exception


def _unknown_fields(given: Iterable[str], allowed: frozenset[str]) -> None:
    """
    Refuse fields the catalogue does not know.

    Raises:
        WardrobeInvalidValueError: For the first unknown field.

    """
    for field in given:
        if field not in allowed:
            raise WardrobeInvalidValueError("field", field)


class WardrobeCatalogue(WardrobeLists):
    """The household's catalogue of clothes, loaded once and kept in memory."""

    def __init__(self, store: WardrobeCatalogueStore) -> None:
        """Create an empty catalogue backed by the given store."""
        super().__init__()
        self._store = store
        self._listeners: list[Callable[[], None]] = []
        self._locations: dict[str, Location] = {}
        self._photos_in_use: set[str] = set()
        self._unused_photos: dict[str, datetime] = {}

    async def async_load(self) -> None:
        """Replace the in-memory catalogue with the stored one, or start a new one with the default lists."""
        data = await self._store.async_load()
        if not data:
            self._lists = build_default_lists()
            self._store.async_schedule_save(self.as_dict)
            return

        self._locations = {raw["id"]: Location.from_dict(raw) for raw in data.get("locations", [])}
        stored_lists = data.get("lists", {})
        self._lists = {
            kind: {raw["id"]: ListEntry.from_dict(raw) for raw in stored_lists.get(kind.value, [])} for kind in ListKind
        }
        if missing := [kind for kind in ListKind if kind.value not in stored_lists]:
            self._lists.update(build_default_lists(missing))
            self._store.async_schedule_save(self.as_dict)
        self._items = {raw["id"]: Item.from_dict(raw) for raw in data.get("items", [])}
        self._photos_in_use = {item.photo for item in self._items.values() if item.photo}
        self._unused_photos = {
            photo_id: dt_util.parse_datetime(since) or dt_util.utcnow()
            for photo_id, since in data.get("unused_photos", {}).items()
        }

    async def async_save(self) -> None:
        """Write the catalogue now. A reload reads storage again, so unloading must not leave a change waiting."""
        await self._store.async_save(self.as_dict())

    @callback
    def async_add_listener(self, listener: Callable[[], None]) -> Callable[[], None]:
        """
        Call `listener` after every change to the catalogue.

        Returns:
            A callable that removes the listener again.

        """
        self._listeners.append(listener)
        return lambda: self._listeners.remove(listener)

    @callback
    def _async_changed(self) -> None:
        """Save the catalogue, note which Photos came into or went out of use, and tell every listener it changed."""
        in_use = {item.photo for item in self._items.values() if item.photo}
        self._unused_photos.update(dict.fromkeys(self._photos_in_use - in_use, dt_util.utcnow()))
        for photo_id in in_use & self._unused_photos.keys():
            del self._unused_photos[photo_id]
        self._photos_in_use = in_use
        self._store.async_schedule_save(self.as_dict)
        for listener in list(self._listeners):
            listener()

    def as_dict(self) -> dict[str, Any]:
        """
        Return the catalogue in its stored form.

        Returns:
            A JSON-serializable dict.

        """
        return {
            "locations": [location.as_dict() for location in self._locations.values()],
            "lists": {kind.value: [entry.as_dict() for entry in self._lists[kind].values()] for kind in ListKind},
            "items": [item.as_dict() for item in self._items.values()],
            "unused_photos": {photo_id: since.isoformat() for photo_id, since in self._unused_photos.items()},
        }

    @callback
    def add_photo(self, photo_id: str) -> None:
        """Take note of a new Photo, which no Item uses yet."""
        self._unused_photos[photo_id] = dt_util.utcnow()
        self._store.async_schedule_save(self.as_dict)

    @callback
    def take_expired_photos(self) -> set[str]:
        """
        Give up the Photos that have gone unused for longer than UNUSED_PHOTO_LIFETIME, so their files can be deleted.

        Only Photos the catalogue itself saw go unused are given up. A catalogue that starts empty because its file
        was damaged or lost therefore never deletes the Photos the old one used.

        Returns:
            Their ids, which no Item can use any more.

        """
        cutoff = dt_util.utcnow() - UNUSED_PHOTO_LIFETIME
        expired = {photo_id for photo_id, since in self._unused_photos.items() if since < cutoff}
        for photo_id in expired:
            del self._unused_photos[photo_id]
        if expired:
            self._store.async_schedule_save(self.as_dict)
        return expired

    @callback
    def rename_owner(self, old: str, new: str) -> None:
        """Follow a person whose entity ID changed, on every Item they own."""
        owned = [item for item in self._items.values() if item.owner == old]
        for item in owned:
            self._items[item.id] = dataclasses.replace(item, owner=new)
        if owned:
            self._async_changed()

    @property
    def locations(self) -> Mapping[str, Location]:
        """Every Location, by id."""
        return self._locations

    @property
    def items(self) -> Mapping[str, Item]:
        """Every Item, Retired ones included, by id."""
        return self._items

    def item_name(self, item: Item) -> str:
        """
        Return the name an Item is shown under.

        Returns:
            Its typed name, or one built from its other fields.

        """
        return item_name(item, self._lists)

    def items_at(self, location_id: str) -> list[Item]:
        """
        Return the Items in one Location.

        Returns:
            Those Items, in the order they were added.

        """
        return [item for item in self._items.values() if item.location_id == location_id]

    def location_named(self, name: str) -> Location | None:
        """
        Find a Location by its name, ignoring case.

        Returns:
            The Location, or None.

        """
        wanted = name.strip().casefold()
        return next((loc for loc in self._locations.values() if loc.name.casefold() == wanted), None)

    def _location(self, location_id: str) -> Location:
        if (location := self._locations.get(location_id)) is None:
            raise WardrobeNotFoundError("location", location_id)
        return location

    def _item(self, item_id: str) -> Item:
        if (item := self._items.get(item_id)) is None:
            raise WardrobeNotFoundError("item", item_id)
        return item

    def _location_name_free(self, name: str, location_id: str | None = None) -> None:
        if (other := self.location_named(name)) is not None and other.id != location_id:
            raise WardrobeNameTakenError(name)

    @callback
    def add_location(self, name: str, kind: str, area_id: str | None = None) -> Location:
        """
        Add a Location.

        Returns:
            The new Location.

        Raises:
            WardrobeInvalidValueError: If the kind is not one of the fixed Location kinds.

        """
        name = self._clean_name(name)
        self._location_name_free(name)
        try:
            location = Location(id=ulid_now(), name=name, kind=LocationKind(kind), area_id=area_id or None)
        except ValueError as exception:
            raise WardrobeInvalidValueError("kind", kind) from exception
        self._locations[location.id] = location
        self._async_changed()
        return location

    @callback
    def update_location(self, location_id: str, changes: Mapping[str, Any]) -> Location:
        """
        Rename a Location, or change its kind or area.

        Returns:
            The changed Location.

        Raises:
            WardrobeInvalidValueError: If the kind is not one of the fixed Location kinds.

        """
        location = self._location(location_id)
        _unknown_fields(changes, LOCATION_FIELDS)
        values: dict[str, Any] = {}
        if "name" in changes:
            values["name"] = self._clean_name(changes["name"])
            self._location_name_free(values["name"], location_id)
        if "kind" in changes:
            try:
                values["kind"] = LocationKind(changes["kind"])
            except ValueError as exception:
                raise WardrobeInvalidValueError("kind", changes["kind"]) from exception
        if "area_id" in changes:
            values["area_id"] = _optional_text("area_id", changes["area_id"])
        location = dataclasses.replace(location, **values)
        self._locations[location_id] = location
        self._async_changed()
        return location

    @callback
    def delete_location(self, location_id: str) -> None:
        """
        Delete a Location that holds no Items.

        Raises:
            WardrobeInUseError: If Items are still in it.

        """
        location = self._location(location_id)
        if count := len(self.items_at(location_id)):
            raise WardrobeInUseError(location.name, count)
        del self._locations[location_id]
        self._async_changed()

    def _apply_item_fields(self, item: Item, changes: Mapping[str, Any]) -> Item:
        """
        Return the Item with the changes applied, after checking every one of them.

        Raises:
            WardrobeInvalidValueError: If a value is invalid, or the Subtype does not belong to the Type.

        """
        _unknown_fields(changes, ITEM_FIELDS)
        values: dict[str, Any] = {}
        for field in ("name", "size", "owner", "photo"):
            if field in changes:
                values[field] = _optional_text(field, changes[field])
        photo = values.get("photo")
        if photo and photo not in self._photos_in_use and photo not in self._unused_photos:
            raise WardrobeInvalidValueError("photo", photo)
        if "main_colour" in changes:
            values["main_colour"] = _colour("main_colour", changes["main_colour"])
        if "accent_colours" in changes:
            colours = changes["accent_colours"] or []
            if not isinstance(colours, list | tuple):
                raise WardrobeInvalidValueError("accent_colours", colours)
            values["accent_colours"] = tuple(dict.fromkeys(_colour("accent_colours", c) for c in colours))
        for kind in ListKind:
            field = f"{kind.value}_id"
            if field in changes:
                value = _optional_text(field, changes[field])
                if value is None and kind is ListKind.TYPE:
                    raise WardrobeInvalidValueError(field, value)
                if value is not None:
                    self._entry(kind, value)
                values[field] = value

        updated = dataclasses.replace(item, **values)
        if updated.subtype_id and self._lists[ListKind.SUBTYPE][updated.subtype_id].parent_id != updated.type_id:
            if "subtype_id" in changes:
                raise WardrobeInvalidValueError("subtype_id", updated.subtype_id)
            updated = dataclasses.replace(updated, subtype_id=None)
        return updated

    @callback
    def add_item(self, location_id: str, fields: Mapping[str, Any]) -> Item:
        """
        Add an Item to a Location. `type_id` and `main_colour` are required.

        Returns:
            The new Item.

        """
        self._location(location_id)
        base = Item(
            id=ulid_now(),
            type_id="",
            main_colour=_colour("main_colour", fields.get("main_colour")),
            location_id=location_id,
            last_moved=dt_util.utcnow(),
        )
        item = self._apply_item_fields(base, {"type_id": None, **fields})
        self._items[item.id] = item
        self._async_changed()
        return item

    @callback
    def update_item(self, item_id: str, changes: Mapping[str, Any]) -> Item:
        """
        Change an Item's fields. Changing the Type drops a Subtype that does not belong to the new one.

        Returns:
            The changed Item.

        """
        item = self._apply_item_fields(self._item(item_id), changes)
        self._items[item_id] = item
        self._async_changed()
        return item

    @callback
    def move_item(self, item_id: str, location_id: str) -> Item:
        """
        Move an Item to another Location. Moving it where it already is changes nothing.

        Returns:
            The Item after the Move.

        Raises:
            WardrobeItemRetiredError: If the Item is Retired.

        """
        item = self._item(item_id)
        self._location(location_id)
        if item.retired:
            raise WardrobeItemRetiredError(self.item_name(item))
        if item.location_id == location_id:
            return item
        item = dataclasses.replace(item, location_id=location_id, last_moved=dt_util.utcnow())
        self._items[item_id] = item
        self._async_changed()
        return item

    @callback
    def move_all(self, from_location_id: str, to_location_id: str) -> int:
        """
        Move every Item in one Location to another.

        Returns:
            How many Items were Moved.

        """
        self._location(from_location_id)
        self._location(to_location_id)
        if from_location_id == to_location_id:
            return 0
        moved = self.items_at(from_location_id)
        now = dt_util.utcnow()
        for item in moved:
            self._items[item.id] = dataclasses.replace(item, location_id=to_location_id, last_moved=now)
        if moved:
            self._async_changed()
        return len(moved)

    @callback
    def retire_item(self, item_id: str) -> Item:
        """
        Retire an Item: it stays on record, without a Location.

        Returns:
            The Retired Item.

        """
        item = self._item(item_id)
        if item.retired:
            return item
        item = dataclasses.replace(item, location_id=None, last_moved=dt_util.utcnow())
        self._items[item_id] = item
        self._async_changed()
        return item

    @callback
    def unretire_item(self, item_id: str, location_id: str) -> Item:
        """
        Bring a Retired Item back, into the given Location.

        Returns:
            The Item, back in a Location.

        """
        item = self._item(item_id)
        self._location(location_id)
        if not item.retired:
            return item
        item = dataclasses.replace(item, location_id=location_id, last_moved=dt_util.utcnow())
        self._items[item_id] = item
        self._async_changed()
        return item

    @callback
    def delete_item(self, item_id: str) -> None:
        """Delete an Item for good, as for one added by mistake."""
        self._item(item_id)
        del self._items[item_id]
        self._async_changed()
