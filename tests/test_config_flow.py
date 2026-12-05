"""Tests for the config flow: one confirmation step, and only ever one entry."""

from pytest_homeassistant.common import MockConfigEntry

from custom_components.wardrobe.const import DOMAIN
from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType


async def test_user_flow_creates_the_catalogue(hass: HomeAssistant) -> None:
    """Confirming the empty form creates the entry, with nothing stored in its data."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})

    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"

    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Wardrobe"
    assert result["data"] == {}


async def test_second_entry_is_refused(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    """A household has one catalogue, so a second setup aborts."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "single_instance_allowed"
