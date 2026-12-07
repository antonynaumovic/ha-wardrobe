"""The editable lists a new catalogue starts with. The user changes them freely afterwards."""

from collections.abc import Iterable

from homeassistant.util.ulid import ulid_now

from .models import ListEntry, ListKind

DEFAULT_TYPES: dict[str, tuple[str, ...]] = {
    "Belt": (),
    "Coat": ("Overcoat", "Parka", "Trench coat"),
    "Dress": (),
    "Gloves": (),
    "Hat": ("Beanie", "Cap"),
    "Jacket": ("Blazer", "Bomber", "Denim jacket"),
    "Jumper": ("Cardigan", "Hoodie", "Sweatshirt"),
    "Scarf": (),
    "Shirt": ("Flannel", "Oxford", "Polo"),
    "Shoes": ("Boots", "Loafers", "Sandals", "Trainers"),
    "Skirt": (),
    "Socks": (),
    "T-shirt": ("Long-sleeve", "Vest"),
    "Trousers": ("Chinos", "Jeans", "Joggers", "Shorts"),
    "Underwear": (),
}

DEFAULT_PATTERNS: tuple[str, ...] = ("Camouflage", "Checked", "Floral", "Graphic", "Polka dot", "Striped")

DEFAULT_FITS: tuple[str, ...] = ("Oversized", "Regular", "Relaxed", "Skinny", "Slim")

DEFAULT_MATERIALS: tuple[str, ...] = (
    "Cashmere",
    "Cotton",
    "Denim",
    "Fleece",
    "Leather",
    "Linen",
    "Nylon",
    "Polyester",
    "Silk",
    "Suede",
    "Viscose",
    "Wool",
)

# Brands start empty: nobody's list of brands is anyone else's.
DEFAULT_LISTS: dict[ListKind, tuple[str, ...]] = {
    ListKind.BRAND: (),
    ListKind.FIT: DEFAULT_FITS,
    ListKind.MATERIAL: DEFAULT_MATERIALS,
    ListKind.PATTERN: DEFAULT_PATTERNS,
}


def build_default_lists(kinds: Iterable[ListKind] = ListKind) -> dict[ListKind, dict[str, ListEntry]]:
    """
    Build the starting lists, each entry with a fresh id.

    Args:
        kinds: The lists to build. A Subtype list is only built together with its Types.

    Returns:
        The lists asked for, keyed by kind, each mapping entry id to entry.

    """
    wanted = set(kinds)
    lists: dict[ListKind, dict[str, ListEntry]] = {kind: {} for kind in wanted}

    def add(kind: ListKind, name: str, parent_id: str | None = None) -> ListEntry:
        entry = ListEntry(id=ulid_now(), name=name, parent_id=parent_id)
        lists[kind][entry.id] = entry
        return entry

    if ListKind.TYPE in wanted:
        for type_name, subtype_names in DEFAULT_TYPES.items():
            type_entry = add(ListKind.TYPE, type_name)
            if ListKind.SUBTYPE in wanted:
                for subtype_name in subtype_names:
                    add(ListKind.SUBTYPE, subtype_name, type_entry.id)
    for kind, names in DEFAULT_LISTS.items():
        if kind in wanted:
            for name in names:
                add(kind, name)

    return lists
