"""
Photos: shrunk on arrival, kept as files in the config directory, and removed once no Item uses them.

Each Photo is stored twice, as `<id>.jpg` at most FULL_SIZE pixels on its longer side and `<id>_thumb.jpg` at most
THUMB_SIZE. The config directory is part of every backup, which is why Photos live there and not in the media folder.
"""

import asyncio
import io
from pathlib import Path
import re
import time

import aiohttp
from PIL import Image, ImageOps, UnidentifiedImageError

from custom_components.wardrobe.const import DOMAIN
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util.ulid import ulid_now

from .errors import WardrobePhotoDownloadError, WardrobePhotoError

FULL_SIZE = 1600
THUMB_SIZE = 400
JPEG_QUALITY = 85
MAX_UPLOAD_BYTES = 15 * 1024 * 1024
DOWNLOAD_TIMEOUT = 20
# An upload is only attached to an Item by a second request, so a Photo nobody uses yet is kept this long.
UNUSED_GRACE_SECONDS = 3600

_PHOTO_ID = re.compile(r"^[0-9A-HJKMNP-TV-Z]{26}$")


def is_photo_id(value: str) -> bool:
    """
    Tell whether a value has the shape of a Photo id.

    Returns:
        True for a Photo id, which is a ULID.

    """
    return bool(_PHOTO_ID.match(value))


def _encode(image: Image.Image, longest_side: int) -> bytes:
    copy = image.copy()
    copy.thumbnail((longest_side, longest_side))
    buffer = io.BytesIO()
    copy.save(buffer, format="JPEG", quality=JPEG_QUALITY, optimize=True)
    return buffer.getvalue()


def _process(data: bytes) -> tuple[bytes, bytes]:
    """
    Turn any picture Pillow reads into an upright full-size and thumbnail JPEG.

    Returns:
        The full-size and the thumbnail JPEG.

    Raises:
        WardrobePhotoError: If the data is not a picture Pillow can read.

    """
    try:
        with Image.open(io.BytesIO(data)) as opened:
            upright = ImageOps.exif_transpose(opened)
            if upright.mode in {"RGBA", "LA", "P"}:
                rgba = upright.convert("RGBA")
                image = Image.new("RGB", rgba.size, "white")
                image.paste(rgba, mask=rgba.getchannel("A"))
            else:
                image = upright.convert("RGB")
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError) as exception:
        raise WardrobePhotoError("unreadable") from exception
    return _encode(image, FULL_SIZE), _encode(image, THUMB_SIZE)


class WardrobePhotos:
    """The Photo files of the catalogue."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Keep Photos in `<config>/wardrobe/photos`."""
        self._hass = hass
        self.directory = Path(hass.config.path(DOMAIN, "photos"))

    def path(self, photo_id: str, *, thumbnail: bool = False) -> Path | None:
        """
        Return where a Photo's file would be.

        Returns:
            The path, or None when `photo_id` is not a Photo id at all — which also keeps a request from naming any
            other file.

        """
        if not is_photo_id(photo_id):
            return None
        return self.directory / (f"{photo_id}_thumb.jpg" if thumbnail else f"{photo_id}.jpg")

    async def async_add(self, data: bytes) -> str:
        """
        Store a picture as a new Photo.

        Returns:
            The new Photo's id.

        Raises:
            WardrobePhotoError: If the data is too large or not a picture.

        """
        if len(data) > MAX_UPLOAD_BYTES:
            raise WardrobePhotoError("too_large")
        photo_id = ulid_now()
        await self._hass.async_add_executor_job(self._save, photo_id, data)
        return photo_id

    def _save(self, photo_id: str, data: bytes) -> None:
        full, thumbnail = _process(data)
        self.directory.mkdir(parents=True, exist_ok=True)
        (self.directory / f"{photo_id}.jpg").write_bytes(full)
        (self.directory / f"{photo_id}_thumb.jpg").write_bytes(thumbnail)

    async def async_download(self, url: str) -> str:
        """
        Fetch a picture from a web address and store it as a new Photo.

        Returns:
            The new Photo's id.

        Raises:
            WardrobePhotoDownloadError: If the address is not http(s), cannot be fetched, or is not a picture.

        """
        if not url.lower().startswith(("http://", "https://")):
            raise WardrobePhotoDownloadError(url, "not_http")
        session = async_get_clientsession(self._hass)
        try:
            async with asyncio.timeout(DOWNLOAD_TIMEOUT), session.get(url) as response:
                if response.status != 200:
                    raise WardrobePhotoDownloadError(url, f"http_{response.status}")
                if not response.content_type.startswith("image/"):
                    raise WardrobePhotoDownloadError(url, "not_an_image")
                data = await response.content.read(MAX_UPLOAD_BYTES + 1)
        except (TimeoutError, aiohttp.ClientError) as exception:
            raise WardrobePhotoDownloadError(url, "unreachable") from exception
        return await self.async_add(data)

    async def async_remove_unused(self, used: set[str]) -> None:
        """Delete the files of Photos no Item uses, once they are older than the grace period."""
        await self._hass.async_add_executor_job(self._remove_unused, used)

    def _remove_unused(self, used: set[str]) -> None:
        if not self.directory.is_dir():
            return
        cutoff = time.time() - UNUSED_GRACE_SECONDS
        for file in self.directory.glob("*.jpg"):
            if file.stem.removesuffix("_thumb") not in used and file.stat().st_mtime < cutoff:
                file.unlink(missing_ok=True)
