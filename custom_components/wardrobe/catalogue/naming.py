"""The Item name shown when the user typed none."""

from collections.abc import Mapping

from .models import Item, ListEntry, ListKind


def item_name(item: Item, lists: Mapping[ListKind, Mapping[str, ListEntry]]) -> str:
    """
    Return the Item's typed name, or one built from its Main colour, Pattern and Subtype or Type.

    Returns:
        A name such as "Navy striped Oxford".

    """
    if item.name:
        return item.name

    words = [item.main_colour.label]
    if item.pattern_id and (pattern := lists[ListKind.PATTERN].get(item.pattern_id)):
        words.append(pattern.name.lower())
    kind_entry = (item.subtype_id and lists[ListKind.SUBTYPE].get(item.subtype_id)) or lists[ListKind.TYPE].get(
        item.type_id
    )
    if kind_entry:
        words.append(kind_entry.name)

    text = " ".join(words)
    return text[:1].upper() + text[1:]
