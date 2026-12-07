"""
The editable lists a new catalogue starts with. The user changes them freely afterwards.

The entries draw on the Fashionpedia ontology (https://fashionpedia.github.io/home/), kept to everyday clothes and
named in British English.
"""

from collections.abc import Iterable

from homeassistant.util.ulid import ulid_now

from .models import ListEntry, ListKind

DEFAULT_TYPES: dict[str, tuple[str, ...]] = {
    "Bag": (),
    "Belt": (),
    "Coat": ("Duffle coat", "Overcoat", "Parka", "Pea coat", "Puffer coat", "Raincoat", "Trench coat"),
    "Dress": ("Shirt dress", "Slip dress", "Sundress", "Wrap dress"),
    "Gloves": (),
    "Hat": ("Beanie", "Cap"),
    "Jacket": (
        "Biker jacket",
        "Blazer",
        "Bomber",
        "Denim jacket",
        "Puffer jacket",
        "Track jacket",
        "Windbreaker",
    ),
    "Jumper": ("Cardigan", "Hoodie", "Sweatshirt"),
    "Jumpsuit": (),
    "Scarf": (),
    "Shirt": ("Blouse", "Flannel", "Oxford", "Polo"),
    "Shoes": ("Boots", "Loafers", "Sandals", "Trainers"),
    "Shorts": ("Bermuda", "Cargo shorts", "Swim shorts"),
    "Skirt": ("Skater skirt", "Wrap skirt"),
    "Socks": (),
    "T-shirt": ("Henley", "Long-sleeve", "Vest"),
    "Tie": (),
    "Tights": (),
    "Top": ("Camisole", "Crop top", "Tank top", "Tunic"),
    "Trousers": ("Cargo trousers", "Chinos", "Jeans", "Joggers", "Leggings"),
    "Underwear": (),
    "Waistcoat": (),
}

DEFAULT_PATTERNS: tuple[str, ...] = (
    "Abstract",
    "Animal print",
    "Argyle",
    "Camouflage",
    "Checked",
    "Fair Isle",
    "Floral",
    "Geometric",
    "Graphic",
    "Herringbone",
    "Houndstooth",
    "Paisley",
    "Polka dot",
    "Striped",
)

DEFAULT_FITS: tuple[str, ...] = (
    "Bootcut",
    "Flared",
    "Oversized",
    "Regular",
    "Relaxed",
    "Skinny",
    "Slim",
    "Straight",
    "Tapered",
    "Wide leg",
)

DEFAULT_MATERIALS: tuple[str, ...] = (
    "Canvas",
    "Cashmere",
    "Corduroy",
    "Cotton",
    "Denim",
    "Fleece",
    "Jersey",
    "Leather",
    "Linen",
    "Nylon",
    "Polyester",
    "Rubber",
    "Satin",
    "Silk",
    "Suede",
    "Tweed",
    "Velvet",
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
