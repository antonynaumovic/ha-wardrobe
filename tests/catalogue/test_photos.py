"""Tests for Photo files: shrinking, storing, downloading and cleaning up."""

import asyncio
import io
from pathlib import Path
import socket
from typing import Any
from unittest.mock import MagicMock

import aiohttp
from aiohttp import web
from PIL import Image, UnidentifiedImageError
import pytest
from pytest_aiohttp import AiohttpServer
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker

from custom_components.wardrobe.catalogue import WardrobePhotoDownloadError, WardrobePhotoError, photos as photos_module
from custom_components.wardrobe.catalogue.photos import FULL_SIZE, MAX_UPLOAD_BYTES, THUMB_SIZE, WardrobePhotos
from homeassistant.core import HomeAssistant

URL = "https://example.com/shirt.png"


@pytest.fixture
def photos(hass: HomeAssistant, photo_directory: Path) -> WardrobePhotos:
    """Return the Photo store, writing into the temporary config directory."""
    return WardrobePhotos(hass)


async def test_photo_is_stored_shrunk_with_a_thumbnail(
    photos: WardrobePhotos, photo_directory: Path, png_bytes: bytes
) -> None:
    """A large PNG becomes a full-size and a thumbnail JPEG, its transparency flattened onto white."""
    photo_id = await photos.async_add(png_bytes)

    with Image.open(photo_directory / f"{photo_id}.jpg") as full:
        assert full.format == "JPEG"
        assert full.size == (FULL_SIZE, FULL_SIZE // 2)
        left, right = full.getpixel((10, 10)), full.getpixel((FULL_SIZE - 10, 10))
    with Image.open(photo_directory / f"{photo_id}_thumb.jpg") as thumbnail:
        assert thumbnail.size == (THUMB_SIZE, THUMB_SIZE // 2)
    assert all(channel > 245 for channel in left)
    assert right[0] > 240
    assert right[1] < 20
    assert photos.path(photo_id) == photo_directory / f"{photo_id}.jpg"


async def test_photo_is_turned_upright(photos: WardrobePhotos, photo_directory: Path) -> None:
    """A picture tagged as rotated is stored the way it is meant to be seen."""
    image = Image.new("RGB", (200, 100), "blue")
    exif = image.getexif()
    exif[0x0112] = 6  # Orientation: rotate 90° clockwise to view.
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", exif=exif)

    photo_id = await photos.async_add(buffer.getvalue())

    with Image.open(photo_directory / f"{photo_id}.jpg") as stored:
        assert stored.size == (100, 200)


@pytest.mark.parametrize(
    ("data", "reason"),
    [
        (b"not a picture", "unreadable"),
        (b"\0" * (MAX_UPLOAD_BYTES + 1), "too_large"),
    ],
    ids=["unreadable", "too_large"],
)
async def test_unusable_upload_is_refused(
    photos: WardrobePhotos, photo_directory: Path, data: bytes, reason: str
) -> None:
    """Data that is not a picture, or too much of it, is refused and nothing is written."""
    with pytest.raises(WardrobePhotoError) as raised:
        await photos.async_add(data)

    assert raised.value.placeholders == {"reason": reason}
    assert not photo_directory.exists()


def test_path_refuses_anything_but_a_photo_id(photos: WardrobePhotos) -> None:
    """A request cannot name any other file."""
    assert photos.path("../../secrets") is None
    assert photos.path("01ARZ3NDEKTSV4RRFFQ69G5FAV\n") is None
    assert photos.path("01ARZ3NDEKTSV4RRFFQ69G5FAV.jpg") is None


async def test_photo_is_downloaded(
    photos: WardrobePhotos, photo_directory: Path, png_bytes: bytes, download_mock: AiohttpClientMocker
) -> None:
    """A picture at a web address is fetched and stored like an upload."""
    download_mock.get(URL, content=png_bytes, headers={"Content-Type": "image/png"})

    photo_id = await photos.async_download(URL)

    assert (photo_directory / f"{photo_id}_thumb.jpg").is_file()


@pytest.mark.parametrize("error", [SyntaxError, ValueError, OSError, UnidentifiedImageError])
async def test_damaged_picture_is_unreadable_whatever_pillow_raises(
    photos: WardrobePhotos, monkeypatch: pytest.MonkeyPatch, error: type[Exception]
) -> None:
    """Pillow's decoders raise many kinds of error on damaged data; each is the same refusal."""
    monkeypatch.setattr(Image, "open", MagicMock(side_effect=error("broken")))

    with pytest.raises(WardrobePhotoError) as raised:
        await photos.async_add(b"damaged")

    assert raised.value.placeholders == {"reason": "unreadable"}


@pytest.mark.usefixtures("socket_enabled")
async def test_home_network_address_is_never_contacted(
    photos: WardrobePhotos, aiohttp_server: AiohttpServer, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Nobody can have Home Assistant call a device at home for them, by address or by name."""

    async def resolve(_resolver: object, host: str, port: int = 0, family: int = 0) -> list[dict[str, Any]]:
        return [
            {"hostname": host, "host": address, "port": port, "family": kind, "proto": 0, "flags": 0}
            for address, kind in (
                ("::1", socket.AF_INET6),
                ("127.0.0.1", socket.AF_INET),
                ("127.0.0.2", socket.AF_INET),
            )
        ]

    monkeypatch.setattr(aiohttp.ThreadedResolver, "resolve", resolve)
    calls: list[str] = []

    async def answer(request: web.Request) -> web.Response:
        calls.append(request.path)
        return web.Response()

    app = web.Application()
    app.router.add_get("/toggle", answer)
    server = await aiohttp_server(app)

    for host in ("127.0.0.1", "printer.example.com", "[::1]", "[::ffff:127.0.0.1]"):
        with pytest.raises(WardrobePhotoDownloadError) as raised:
            await photos.async_download(f"http://{host}:{server.port}/toggle")
        assert raised.value.placeholders["reason"] == "not_public"
    assert calls == []


@pytest.mark.usefixtures("socket_enabled")
async def test_redirect_into_the_home_network_is_not_followed(
    photos: WardrobePhotos, aiohttp_server: AiohttpServer, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A public address cannot pass the request on to one at home."""

    async def redirect(request: web.Request) -> web.Response:
        raise web.HTTPFound("http://192.168.1.10/toggle")

    app = web.Application()
    app.router.add_get("/shirt.png", redirect)
    server = await aiohttp_server(app)
    monkeypatch.setattr(photos_module, "is_public", lambda address: address == "127.0.0.1")

    with pytest.raises(WardrobePhotoDownloadError) as raised:
        await photos.async_download(f"http://127.0.0.1:{server.port}/shirt.png")

    assert raised.value.placeholders["reason"] == "not_public"


@pytest.mark.parametrize(
    ("address", "public"),
    [
        ("93.184.215.14", True),
        ("2606:4700::1111", False),
        ("64:ff9b::c0a8:101", False),
        ("10.0.0.5", False),
        ("192.168.1.10", False),
        ("169.254.169.254", False),
        ("100.64.0.1", False),
        ("0.0.0.0", False),
        ("::1", False),
        ("fd00::1", False),
        ("fe80::1%eth0", False),
        ("::ffff:192.168.1.10", False),
    ],
)
def test_only_internet_addresses_are_public(address: str, public: bool) -> None:
    """Every private, loopback, link-local and shared range may be the home network, and so may any IPv6 address."""
    assert photos_module.is_public(address) is public


@pytest.mark.usefixtures("socket_enabled")
async def test_photo_arriving_in_pieces_is_downloaded_whole(
    photos: WardrobePhotos,
    photo_directory: Path,
    png_bytes: bytes,
    aiohttp_server: AiohttpServer,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A picture the server sends in several pieces is read to its end."""
    monkeypatch.setattr(photos_module, "is_public", lambda _address: True)

    async def send_in_pieces(request: web.Request) -> web.StreamResponse:
        response = web.StreamResponse(headers={"Content-Type": "image/png"})
        await response.prepare(request)
        middle = len(png_bytes) // 2
        await response.write(png_bytes[:middle])
        await asyncio.sleep(0.05)
        await response.write(png_bytes[middle:])
        return response

    app = web.Application()
    app.router.add_get("/shirt.png", send_in_pieces)
    server = await aiohttp_server(app)

    photo_id = await photos.async_download(str(server.make_url("/shirt.png")))

    assert (photo_directory / f"{photo_id}.jpg").is_file()


@pytest.mark.parametrize(
    ("url", "response", "reason"),
    [
        ("ftp://example.com/shirt.png", None, "not_http"),
        (URL, {"status": 404}, "http_404"),
        (URL, {"text": "<html></html>", "headers": {"Content-Type": "text/html"}}, "not_an_image"),
        (URL, {"exc": aiohttp.ClientError()}, "unreachable"),
        (URL, {"exc": TimeoutError()}, "unreachable"),
    ],
    ids=["not_http", "http_404", "not_an_image", "client_error", "timeout"],
)
async def test_failed_download_says_why(
    photos: WardrobePhotos,
    download_mock: AiohttpClientMocker,
    url: str,
    response: dict | None,
    reason: str,
) -> None:
    """Each way a download can fail is reported with the address and a reason."""
    if response is not None:
        download_mock.get(url, **response)

    with pytest.raises(WardrobePhotoDownloadError) as raised:
        await photos.async_download(url)

    assert raised.value.placeholders == {"url": url, "reason": reason}


async def test_only_the_named_photos_are_deleted(
    photos: WardrobePhotos, photo_directory: Path, png_bytes: bytes
) -> None:
    """Both files of a deleted Photo go, every other Photo stays, and one already gone is no error."""
    kept = await photos.async_add(png_bytes)
    deleted = await photos.async_add(png_bytes)

    await photos.async_delete({deleted})
    await photos.async_delete({deleted})

    assert {file.name for file in photo_directory.iterdir()} == {f"{kept}.jpg", f"{kept}_thumb.jpg"}
