"""Shared fixtures for the wardrobe tests."""

import asyncio
from collections.abc import Generator
import io
import logging
from pathlib import Path

from PIL import Image
import pytest
from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker

from custom_components.wardrobe.catalogue import ListKind, WardrobeCatalogue, photos as photos_module
from custom_components.wardrobe.const import DOMAIN
from homeassistant.core import HomeAssistant


@pytest.fixture(autouse=True)
def fail_on_deprecation_report(caplog: pytest.LogCaptureFixture) -> Generator[None]:
    """Fail a test when Home Assistant logs a deprecation this integration caused."""
    yield
    reports = [
        message
        for record in [*caplog.get_records("setup"), *caplog.get_records("call")]
        if record.levelno >= logging.WARNING
        and DOMAIN in (message := record.getMessage())
        and message.startswith(("Detected that custom integration", "The deprecated"))
    ]
    assert not reports, "\n".join(reports)


@pytest.fixture
def config_entry() -> MockConfigEntry:
    """Return the catalogue's config entry, not yet added to Home Assistant."""
    return MockConfigEntry(domain=DOMAIN, title="Wardrobe", data={})


@pytest.fixture
def photo_directory(hass: HomeAssistant, tmp_path: Path) -> Path:
    """
    Move the config directory into a temporary one, so Photos written by a test land there.

    Returns:
        Where the catalogue keeps its Photos.

    """
    hass.config.config_dir = str(tmp_path)
    return tmp_path / DOMAIN / "photos"


@pytest.fixture
def download_mock(aioclient_mock: AiohttpClientMocker, monkeypatch: pytest.MonkeyPatch) -> AiohttpClientMocker:
    """Answer Photo downloads from the mock, as they do not use Home Assistant's own session."""
    monkeypatch.setattr(
        photos_module, "create_download_session", lambda: aioclient_mock.create_session(asyncio.get_running_loop())
    )
    return aioclient_mock


@pytest.fixture
def png_bytes() -> bytes:
    """
    Return a 2000x1000 PNG whose left half is transparent and right half red.

    Returns:
        The encoded PNG.

    """
    image = Image.new("RGBA", (2000, 1000), (0, 0, 0, 0))
    image.paste((255, 0, 0, 255), (1000, 0, 2000, 1000))
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


@pytest.fixture
async def init_integration(
    hass: HomeAssistant,
    photo_directory: Path,
    config_entry: MockConfigEntry,
) -> MockConfigEntry:
    """
    Set up the integration, then fill the catalogue: a wardrobe with a navy striped Oxford in it, and a laundry.

    Returns:
        The config entry, now loaded.

    """
    config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    catalogue = config_entry.runtime_data.catalogue
    wardrobe = catalogue.add_location("Bedroom wardrobe", "wardrobe")
    catalogue.add_location("Laundry", "laundry")
    catalogue.add_item(
        wardrobe.id,
        {
            "type_id": _entry_id(catalogue, ListKind.TYPE, "Shirt"),
            "subtype_id": _entry_id(catalogue, ListKind.SUBTYPE, "Oxford"),
            "pattern_id": _entry_id(catalogue, ListKind.PATTERN, "Striped"),
            "material_id": _entry_id(catalogue, ListKind.MATERIAL, "Cotton"),
            "brand_id": catalogue.add_list_entry(ListKind.BRAND, "Uniqlo").id,
            "main_colour": "navy",
            "accent_colours": ["white"],
            "size": "M",
        },
    )
    await hass.async_block_till_done()
    return config_entry


def _entry_id(catalogue: WardrobeCatalogue, kind: ListKind, name: str) -> str:
    return next(entry.id for entry in catalogue.list_entries(kind).values() if entry.name == name)
