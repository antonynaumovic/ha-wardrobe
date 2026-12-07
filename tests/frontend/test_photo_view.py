"""Tests for the Photo views: upload by file or web address, and serve to a logged-in user only."""

from http import HTTPStatus
from pathlib import Path

import aiohttp
import pytest
from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.wardrobe.frontend.photo_view import PHOTOS_URL
from homeassistant.core import HomeAssistant

pytestmark = pytest.mark.integration


def _form(data: bytes) -> aiohttp.FormData:
    form = aiohttp.FormData()
    form.add_field("file", data, filename="shirt.png", content_type="image/png")
    return form


async def test_upload_then_serve(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    hass_client: ClientSessionGenerator,
    png_bytes: bytes,
) -> None:
    """An uploaded file comes back as a Photo id, and both sizes are served as JPEG."""
    client = await hass_client()

    response = await client.post(PHOTOS_URL, data=_form(png_bytes))
    assert response.status == HTTPStatus.OK
    photo_id = (await response.json())["photo_id"]
    catalogue = init_integration.runtime_data.catalogue
    assert catalogue.update_item(next(iter(catalogue.items)), {"photo": photo_id}).photo == photo_id

    full = await client.get(f"{PHOTOS_URL}/{photo_id}")
    thumbnail = await client.get(f"{PHOTOS_URL}/{photo_id}", params={"size": "thumb"})
    assert full.status == thumbnail.status == HTTPStatus.OK
    assert full.content_type == "image/jpeg"
    assert len(await thumbnail.read()) < len(await full.read())
    assert "immutable" in full.headers["Cache-Control"]


async def test_upload_from_a_web_address(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    hass_client: ClientSessionGenerator,
    download_mock: AiohttpClientMocker,
    photo_directory: Path,
    png_bytes: bytes,
) -> None:
    """A JSON body with a url downloads the picture."""
    download_mock.get("https://example.com/shirt.png", content=png_bytes, headers={"Content-Type": "image/png"})
    client = await hass_client()

    response = await client.post(PHOTOS_URL, json={"url": "https://example.com/shirt.png"})

    assert response.status == HTTPStatus.OK
    assert (photo_directory / f"{(await response.json())['photo_id']}.jpg").is_file()


@pytest.mark.parametrize(
    ("request_kwargs", "expected"),
    [
        ({"data": _form(b"not a picture")}, {"translation_key": "invalid_photo", "reason": "unreadable"}),
        ({"json": {"url": "ftp://example.com/x"}}, {"translation_key": "photo_download_failed", "reason": "not_http"}),
    ],
    ids=["unreadable_file", "not_http_url"],
)
async def test_refused_upload_says_why(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    hass_client: ClientSessionGenerator,
    request_kwargs: dict,
    expected: dict,
) -> None:
    """A refused upload is a 400 with the translation key and its placeholders, for the page to show."""
    client = await hass_client()

    response = await client.post(PHOTOS_URL, **request_kwargs)

    assert response.status == HTTPStatus.BAD_REQUEST
    body = await response.json()
    assert body["translation_key"] == expected["translation_key"]
    assert body["placeholders"]["reason"] == expected["reason"]


@pytest.mark.parametrize(
    "request_kwargs",
    [
        {"data": b"{", "headers": {"Content-Type": "application/json"}},
        {"json": {"address": "https://example.com"}},
        {"json": ["https://example.com"]},
        {"data": {"other": "x"}},
    ],
    ids=["not_json", "no_url", "not_an_object", "no_file"],
)
async def test_malformed_upload_is_a_bad_request(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    hass_client: ClientSessionGenerator,
    request_kwargs: dict,
) -> None:
    """A body with neither a url nor a file is refused."""
    client = await hass_client()

    response = await client.post(PHOTOS_URL, **request_kwargs)

    assert response.status == HTTPStatus.BAD_REQUEST


@pytest.mark.parametrize("photo_id", ["01ARZ3NDEKTSV4RRFFQ69G5FAV", "not-a-photo-id"])
async def test_unknown_photo_is_not_found(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    hass_client: ClientSessionGenerator,
    photo_id: str,
) -> None:
    """A Photo id with no file, or something that is not a Photo id at all, is a 404."""
    client = await hass_client()

    response = await client.get(f"{PHOTOS_URL}/{photo_id}")

    assert response.status == HTTPStatus.NOT_FOUND


async def test_views_require_login(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    hass_client_no_auth: ClientSessionGenerator,
    png_bytes: bytes,
) -> None:
    """Without logging in, nothing can be uploaded or fetched."""
    client = await hass_client_no_auth()

    assert (await client.post(PHOTOS_URL, data=_form(png_bytes))).status == HTTPStatus.UNAUTHORIZED
    assert (await client.get(f"{PHOTOS_URL}/01ARZ3NDEKTSV4RRFFQ69G5FAV")).status == HTTPStatus.UNAUTHORIZED


async def test_views_without_a_loaded_entry(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    hass_client: ClientSessionGenerator,
    png_bytes: bytes,
) -> None:
    """Once the catalogue is unloaded the views stay registered but answer that it is unavailable."""
    await hass.config_entries.async_unload(init_integration.entry_id)
    client = await hass_client()

    assert (await client.post(PHOTOS_URL, data=_form(png_bytes))).status == HTTPStatus.SERVICE_UNAVAILABLE
    assert (await client.get(f"{PHOTOS_URL}/01ARZ3NDEKTSV4RRFFQ69G5FAV")).status == HTTPStatus.SERVICE_UNAVAILABLE
