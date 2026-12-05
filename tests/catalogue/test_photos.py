"""Tests for Photo files: shrinking, storing, downloading and cleaning up."""

import io
import os
from pathlib import Path
import time

import aiohttp
from PIL import Image
import pytest
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker

from custom_components.wardrobe.catalogue import WardrobePhotoDownloadError, WardrobePhotoError
from custom_components.wardrobe.catalogue.photos import (
    FULL_SIZE,
    MAX_UPLOAD_BYTES,
    THUMB_SIZE,
    UNUSED_GRACE_SECONDS,
    WardrobePhotos,
)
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
    assert photos.path("01ARZ3NDEKTSV4RRFFQ69G5FAV.jpg") is None


async def test_photo_is_downloaded(
    photos: WardrobePhotos, photo_directory: Path, png_bytes: bytes, aioclient_mock: AiohttpClientMocker
) -> None:
    """A picture at a web address is fetched and stored like an upload."""
    aioclient_mock.get(URL, content=png_bytes, headers={"Content-Type": "image/png"})

    photo_id = await photos.async_download(URL)

    assert (photo_directory / f"{photo_id}_thumb.jpg").is_file()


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
    aioclient_mock: AiohttpClientMocker,
    url: str,
    response: dict | None,
    reason: str,
) -> None:
    """Each way a download can fail is reported with the address and a reason."""
    if response is not None:
        aioclient_mock.get(url, **response)

    with pytest.raises(WardrobePhotoDownloadError) as raised:
        await photos.async_download(url)

    assert raised.value.placeholders == {"url": url, "reason": reason}


async def test_unused_photos_are_removed_after_the_grace_period(
    photos: WardrobePhotos, photo_directory: Path, png_bytes: bytes
) -> None:
    """Old files no Item uses go; files in use, and fresh uploads, stay."""
    used = await photos.async_add(png_bytes)
    old_unused = await photos.async_add(png_bytes)
    fresh_unused = await photos.async_add(png_bytes)
    long_ago = time.time() - UNUSED_GRACE_SECONDS - 60
    for photo_id in (used, old_unused):
        for file in photo_directory.glob(f"{photo_id}*.jpg"):
            os.utime(file, (long_ago, long_ago))

    await photos.async_remove_unused({used})

    remaining = {file.name for file in photo_directory.iterdir()}
    assert remaining == {f"{photo_id}{suffix}.jpg" for photo_id in (used, fresh_unused) for suffix in ("", "_thumb")}


async def test_cleanup_without_a_photo_directory_does_nothing(photos: WardrobePhotos, photo_directory: Path) -> None:
    """Before the first Photo there is no directory, and cleanup does not create one."""
    await photos.async_remove_unused(set())

    assert not photo_directory.exists()
