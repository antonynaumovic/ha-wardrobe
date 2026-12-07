"""The signed address an entity picture points at, so a dashboard `<img>` can load a Photo without the auth header."""

from datetime import datetime, timedelta

from custom_components.wardrobe.frontend import photo_path
from homeassistant.components.http.auth import async_sign_path
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

SIGNATURE_LIFETIME = timedelta(days=30)
RESIGN_BEFORE_EXPIRY = timedelta(days=7)
# How often an entity checks whether its signature is due; a re-signed picture is a new state attribute.
RESIGN_CHECK_INTERVAL = timedelta(days=1)


class WardrobeSignedPhotoUrl:
    """
    One entity's signed Photo address, kept until it nears expiry so the attribute does not change on every write.

    Home Assistant's signing secret is new after every restart, so the first address of a run is always signed fresh.
    """

    def __init__(self, hass: HomeAssistant) -> None:
        """Start with nothing signed."""
        self._hass = hass
        self._photo_id: str | None = None
        self._url: str | None = None
        self._expires: datetime | None = None

    def url(self, photo_id: str | None) -> str | None:
        """
        Return the signed thumbnail address of a Photo.

        Returns:
            The address, or None without a Photo.

        """
        if photo_id is None:
            self._photo_id = self._url = self._expires = None
            return None
        now = dt_util.utcnow()
        if photo_id != self._photo_id or self._expires is None or self._expires - now < RESIGN_BEFORE_EXPIRY:
            self._url = async_sign_path(
                self._hass,
                photo_path(photo_id, thumbnail=True),
                SIGNATURE_LIFETIME,
                use_content_user=True,
            )
            self._photo_id = photo_id
            self._expires = now + SIGNATURE_LIFETIME
        return self._url
