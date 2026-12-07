"""
The catalogue: the integration's source layer. Nothing here imports from the entity platforms.

- catalogue.py: the in-memory catalogue, its Locations and Items, and their rules
- lists.py: the editable lists and the rules for changing entries Items use
- models.py: the records and how each is stored
- naming.py: the Item name built when none was typed
- defaults.py: the lists a new catalogue starts with
- errors.py: why a change was refused
- photos.py: Photo files: shrinking, storing, downloading and cleaning up
- store.py: persistence in Home Assistant's storage
"""

from .catalogue import WardrobeCatalogue
from .errors import (
    WardrobeCatalogueError,
    WardrobeInUseError,
    WardrobeInvalidValueError,
    WardrobeItemRetiredError,
    WardrobeNameTakenError,
    WardrobeNotFoundError,
    WardrobePhotoDownloadError,
    WardrobePhotoError,
)
from .models import Colour, Item, ListEntry, ListKind, Location, LocationKind
from .store import WardrobeCatalogueStore

__all__ = [
    "Colour",
    "Item",
    "ListEntry",
    "ListKind",
    "Location",
    "LocationKind",
    "WardrobeCatalogue",
    "WardrobeCatalogueError",
    "WardrobeCatalogueStore",
    "WardrobeInUseError",
    "WardrobeInvalidValueError",
    "WardrobeItemRetiredError",
    "WardrobeNameTakenError",
    "WardrobeNotFoundError",
    "WardrobePhotoDownloadError",
    "WardrobePhotoError",
]
