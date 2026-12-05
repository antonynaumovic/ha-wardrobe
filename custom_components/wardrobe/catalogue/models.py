"""The catalogue's records: Items, Locations and list entries, and how each is stored."""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Any

from homeassistant.util import dt as dt_util


class LocationKind(StrEnum):
    """What sort of place a Location is. A fixed list, so behaviour can depend on it."""

    AWAY = "away"
    DRAWER = "drawer"
    LAUNDRY = "laundry"
    OTHER = "other"
    SHELF = "shelf"
    WARDROBE = "wardrobe"


class Colour(StrEnum):
    """The fixed palette a Main colour and every Accent colour come from."""

    BEIGE = "beige"
    BLACK = "black"
    BLUE = "blue"
    BROWN = "brown"
    BURGUNDY = "burgundy"
    CAMEL = "camel"
    CHARCOAL = "charcoal"
    CREAM = "cream"
    GOLD = "gold"
    GREEN = "green"
    GREY = "grey"
    LIGHT_BLUE = "light_blue"
    NAVY = "navy"
    OLIVE = "olive"
    ORANGE = "orange"
    PINK = "pink"
    PURPLE = "purple"
    RED = "red"
    SILVER = "silver"
    TEAL = "teal"
    WHITE = "white"
    YELLOW = "yellow"

    @property
    def label(self) -> str:
        """The colour as a word in a generated Item name."""
        return self.value.replace("_", " ")


class ListKind(StrEnum):
    """The editable lists. A Subtype belongs to exactly one Type."""

    BRAND = "brand"
    FIT = "fit"
    MATERIAL = "material"
    PATTERN = "pattern"
    SUBTYPE = "subtype"
    TYPE = "type"


@dataclass(frozen=True, slots=True)
class Location:
    """Anywhere an Item can be at a given moment."""

    id: str
    name: str
    kind: LocationKind
    area_id: str | None = None

    def as_dict(self) -> dict[str, Any]:
        """Return the stored form."""
        return {"id": self.id, "name": self.name, "kind": self.kind.value, "area_id": self.area_id}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Location:
        """Read the stored form."""
        return cls(id=data["id"], name=data["name"], kind=LocationKind(data["kind"]), area_id=data.get("area_id"))


@dataclass(frozen=True, slots=True)
class ListEntry:
    """One entry of an editable list. `parent_id` is the Type of a Subtype, and None for every other list."""

    id: str
    name: str
    parent_id: str | None = None

    def as_dict(self) -> dict[str, Any]:
        """Return the stored form."""
        return {"id": self.id, "name": self.name, "parent_id": self.parent_id}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ListEntry:
        """Read the stored form."""
        return cls(id=data["id"], name=data["name"], parent_id=data.get("parent_id"))


@dataclass(frozen=True, slots=True)
class Item:
    """One physical piece of clothing. It has no Location exactly when it is Retired."""

    id: str
    type_id: str
    main_colour: Colour
    location_id: str | None
    last_moved: datetime
    name: str | None = None
    subtype_id: str | None = None
    owner: str | None = None
    accent_colours: tuple[Colour, ...] = ()
    pattern_id: str | None = None
    fit_id: str | None = None
    brand_id: str | None = None
    material_id: str | None = None
    size: str | None = None
    photo: str | None = None

    @property
    def retired(self) -> bool:
        """Whether the Item has left the household."""
        return self.location_id is None

    def list_entry_id(self, kind: ListKind) -> str | None:
        """
        Return the id of the entry this Item uses from one list.

        Returns:
            The entry's id, or None when the Item uses none from that list.

        """
        return {
            ListKind.BRAND: self.brand_id,
            ListKind.FIT: self.fit_id,
            ListKind.MATERIAL: self.material_id,
            ListKind.PATTERN: self.pattern_id,
            ListKind.SUBTYPE: self.subtype_id,
            ListKind.TYPE: self.type_id,
        }[kind]

    def as_dict(self) -> dict[str, Any]:
        """Return the stored form."""
        return {
            "id": self.id,
            "name": self.name,
            "type_id": self.type_id,
            "subtype_id": self.subtype_id,
            "owner": self.owner,
            "main_colour": self.main_colour.value,
            "accent_colours": [colour.value for colour in self.accent_colours],
            "pattern_id": self.pattern_id,
            "fit_id": self.fit_id,
            "brand_id": self.brand_id,
            "material_id": self.material_id,
            "size": self.size,
            "photo": self.photo,
            "location_id": self.location_id,
            "last_moved": self.last_moved.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Item:
        """Read the stored form."""
        last_moved = dt_util.parse_datetime(data["last_moved"])
        if last_moved is None:
            last_moved = dt_util.utcnow()
        return cls(
            id=data["id"],
            name=data.get("name"),
            type_id=data["type_id"],
            subtype_id=data.get("subtype_id"),
            owner=data.get("owner"),
            main_colour=Colour(data["main_colour"]),
            accent_colours=tuple(Colour(colour) for colour in data.get("accent_colours", [])),
            pattern_id=data.get("pattern_id"),
            fit_id=data.get("fit_id"),
            brand_id=data.get("brand_id"),
            material_id=data.get("material_id"),
            size=data.get("size"),
            photo=data.get("photo"),
            location_id=data.get("location_id"),
            last_moved=last_moved,
        )
