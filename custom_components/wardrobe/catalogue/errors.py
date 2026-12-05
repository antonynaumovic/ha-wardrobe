"""Why a change to the catalogue was refused. Each error names the translation the caller shows the user."""


class WardrobeCatalogueError(Exception):
    """A change the catalogue's rules do not allow."""

    translation_key = "catalogue_error"

    def __init__(self, message: str, **placeholders: str) -> None:
        """Keep the English message for the log and the placeholders for the translated one."""
        super().__init__(message)
        self.placeholders = placeholders


class WardrobeNotFoundError(WardrobeCatalogueError):
    """The Item, Location or list entry does not exist."""

    translation_key = "not_found"

    def __init__(self, kind: str, identifier: str) -> None:
        """Name what was looked for."""
        super().__init__(f"No {kind} with id {identifier}", kind=kind, id=identifier)


class WardrobeNameTakenError(WardrobeCatalogueError):
    """Another Location or list entry already has this name."""

    translation_key = "name_taken"

    def __init__(self, name: str) -> None:
        """Name the clash."""
        super().__init__(f"The name {name} is already taken", name=name)


class WardrobeInUseError(WardrobeCatalogueError):
    """A Location still holds Items, or Items still use a list entry."""

    translation_key = "in_use"

    def __init__(self, name: str, count: int) -> None:
        """Say how many Items are in the way."""
        super().__init__(f"{name} is still used by {count} items", name=name, count=str(count))


class WardrobeItemRetiredError(WardrobeCatalogueError):
    """The Item is Retired, so it cannot be Moved."""

    translation_key = "item_retired"

    def __init__(self, name: str) -> None:
        """Name the Item."""
        super().__init__(f"{name} is retired", name=name)


class WardrobePhotoError(WardrobeCatalogueError):
    """The upload is not a picture the catalogue can read, or it is too large."""

    translation_key = "invalid_photo"

    def __init__(self, reason: str) -> None:
        """Say why the picture was refused."""
        super().__init__(f"Not a usable photo: {reason}", reason=reason)


class WardrobePhotoDownloadError(WardrobeCatalogueError):
    """The photo could not be fetched from the address given."""

    translation_key = "photo_download_failed"

    def __init__(self, url: str, reason: str) -> None:
        """Name the address and what went wrong."""
        super().__init__(f"Could not download {url}: {reason}", url=url, reason=reason)


class WardrobeInvalidValueError(WardrobeCatalogueError):
    """A field has a value the catalogue does not accept."""

    translation_key = "invalid_value"

    def __init__(self, field: str, value: object) -> None:
        """Name the field and the rejected value."""
        super().__init__(f"{value!r} is not a valid {field}", field=field, value=str(value))
