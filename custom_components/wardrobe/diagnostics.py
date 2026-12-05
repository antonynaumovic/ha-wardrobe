"""
Diagnostics support for wardrobe.

https://contributors.home-assistant.io/core/integrations/diagnostics/
"""

from typing import TYPE_CHECKING, Any

from homeassistant.helpers.redact import async_redact_data

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from .data import WardrobeConfigEntry

TO_REDACT = {"owner"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant,
    entry: WardrobeConfigEntry,
) -> dict[str, Any]:
    """
    Return diagnostics for a config entry.

    Returns:
        The entry's state and the catalogue, with every Owner redacted.

    """
    return {
        "entry": {
            "version": entry.version,
            "minor_version": entry.minor_version,
            "state": str(entry.state),
        },
        "catalogue": async_redact_data(entry.runtime_data.catalogue.as_dict(), TO_REDACT),
    }
