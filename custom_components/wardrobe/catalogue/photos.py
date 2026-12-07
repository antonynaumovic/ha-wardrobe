"""
Photos: shrunk on arrival, kept as files in the config directory, and removed once no Item uses them.

Each Photo is stored twice, as `<id>.jpg` at most FULL_SIZE pixels on its longer side and `<id>_thumb.jpg` at most
THUMB_SIZE. The config directory is part of every backup, which is why Photos live there and not in the media folder.
"""

import asyncio
import io
from ipaddress import ip_address
from pathlib import Path
import re
import socket

import aiohttp
from aiohttp import AddrInfoType
from PIL import Image, ImageOps

from custom_components.wardrobe.const import DOMAIN
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import SERVER_SOFTWARE
from homeassistant.util.ssl import get_default_context
from homeassistant.util.ulid import ulid_now

from .errors import WardrobePhotoDownloadError, WardrobePhotoError

FULL_SIZE = 1600
THUMB_SIZE = 400
JPEG_QUALITY = 85
MAX_UPLOAD_BYTES = 15 * 1024 * 1024
DOWNLOAD_TIMEOUT = 20
DOWNLOAD_CHUNK_BYTES = 64 * 1024

_PHOTO_ID = re.compile(r"[0-9A-HJKMNP-TV-Z]{26}")


def is_photo_id(value: str) -> bool:
    """
    Tell whether a value has the shape of a Photo id.

    Returns:
        True for a Photo id, which is a ULID.

    """
    return bool(_PHOTO_ID.fullmatch(value))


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
    except Exception as exception:
        raise WardrobePhotoError("unreadable") from exception
    return _encode(image, FULL_SIZE), _encode(image, THUMB_SIZE)


class WardrobePrivateAddressError(OSError):
    """
    The address, or one it redirects to, is not on the public internet.

    An OSError with one fixed message, because aiohttp then tries a host's next address, and passes the error on
    unchanged when every address was refused.
    """

    def __init__(self) -> None:
        """Set the message."""
        super().__init__("Not a public address")


def is_public(address: str) -> bool:
    """
    Tell whether an IP address is certain to be outside the home network.

    Returns:
        True for a public IPv4 address. An IPv6 address never counts: devices at home have public ones too.

    """
    ip = ip_address(address.partition("%")[0])
    return ip.version == 4 and ip.is_global


def _public_socket(addr_info: AddrInfoType) -> socket.socket:
    """
    Open the socket for one connection, unless it leads into the home network.

    Any user could otherwise have Home Assistant call devices for them. Checking here, on the address about to be
    connected to, covers redirects and a name that resolves differently each time.

    Returns:
        The socket.

    Raises:
        WardrobePrivateAddressError: If the address is not public.

    """
    family, kind, proto, _, address = addr_info
    if not is_public(str(address[0])):
        raise WardrobePrivateAddressError
    return socket.socket(family, kind, proto)


def create_download_session() -> aiohttp.ClientSession:
    """
    Create a session that only connects to public addresses. Home Assistant's shared one cannot be limited like this.

    Returns:
        The session, for the caller to close.

    """
    connector = aiohttp.TCPConnector(
        resolver=aiohttp.ThreadedResolver(),
        happy_eyeballs_delay=None,
        socket_factory=_public_socket,
        ssl=get_default_context(),
    )
    return aiohttp.ClientSession(connector=connector, headers={"User-Agent": SERVER_SOFTWARE})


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
            WardrobePhotoDownloadError: If the address is not http(s) or not public, cannot be fetched, or is not a
                picture.

        """
        if not url.lower().startswith(("http://", "https://")):
            raise WardrobePhotoDownloadError(url, "not_http")
        try:
            async with (
                asyncio.timeout(DOWNLOAD_TIMEOUT),
                create_download_session() as session,
                session.get(url) as response,
            ):
                if response.status != 200:
                    raise WardrobePhotoDownloadError(url, f"http_{response.status}")
                if not response.content_type.startswith("image/"):
                    raise WardrobePhotoDownloadError(url, "not_an_image")
                data = bytearray()
                async for chunk in response.content.iter_chunked(DOWNLOAD_CHUNK_BYTES):
                    data += chunk
                    if len(data) > MAX_UPLOAD_BYTES:
                        break
        except (TimeoutError, aiohttp.ClientError) as exception:
            refused = isinstance(exception, aiohttp.ClientConnectorError) and isinstance(
                exception.os_error, WardrobePrivateAddressError
            )
            raise WardrobePhotoDownloadError(url, "not_public" if refused else "unreachable") from exception
        return await self.async_add(bytes(data))

    async def async_delete(self, photo_ids: set[str]) -> None:
        """Delete the files of these Photos."""
        await self._hass.async_add_executor_job(self._delete, photo_ids)

    def _delete(self, photo_ids: set[str]) -> None:
        for photo_id in photo_ids:
            for thumbnail in (False, True):
                if path := self.path(photo_id, thumbnail=thumbnail):
                    path.unlink(missing_ok=True)
