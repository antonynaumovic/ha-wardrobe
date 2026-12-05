"""Config flow for wardrobe — one confirmation step, nothing to fill in."""

from typing import Any

import probatio

from custom_components.wardrobe.const import DOMAIN
from homeassistant import config_entries


class WardrobeConfigFlowHandler(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle the config flow for wardrobe."""

    VERSION = 1

    async def async_step_user(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> config_entries.ConfigFlowResult:
        """
        Ask the user to confirm, then create the single catalogue entry.

        Returns:
            The confirmation form, or the created config entry.

        """
        if user_input is not None:
            return self.async_create_entry(title="Wardrobe", data={})

        return self.async_show_form(step_id="user", data_schema=probatio.Schema({}))


__all__ = ["WardrobeConfigFlowHandler"]
