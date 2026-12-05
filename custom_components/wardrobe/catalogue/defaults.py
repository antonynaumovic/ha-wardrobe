"""The editable lists a new catalogue starts with. The user changes them freely afterwards."""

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


def build_default_lists() -> dict[ListKind, dict[str, ListEntry]]:
    """
    Build the starting lists, each entry with a fresh id.

    Returns:
        Every list, keyed by kind, each mapping entry id to entry.

    """
    lists: dict[ListKind, dict[str, ListEntry]] = {kind: {} for kind in ListKind}

    def add(kind: ListKind, name: str, parent_id: str | None = None) -> ListEntry:
        entry = ListEntry(id=ulid_now(), name=name, parent_id=parent_id)
        lists[kind][entry.id] = entry
        return entry

    for type_name, subtype_names in DEFAULT_TYPES.items():
        type_entry = add(ListKind.TYPE, type_name)
        for subtype_name in subtype_names:
            add(ListKind.SUBTYPE, subtype_name, type_entry.id)
    for pattern_name in DEFAULT_PATTERNS:
        add(ListKind.PATTERN, pattern_name)
    for fit_name in DEFAULT_FITS:
        add(ListKind.FIT, fit_name)

    return lists
