"""Config flow for Clever."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import CleverApi, CleverApiError
from .const import (
    CONF_BACKEND_API_KEY,
    CONF_EMAIL,
    CONF_FIREBASE_API_KEY,
    CONF_PASSWORD,
    DOMAIN,
)


class CleverConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Clever."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.FlowResult:
        """Handle the initial setup step."""
        errors: dict[str, str] = {}
        if user_input is not None:
            user_input[CONF_EMAIL] = user_input[CONF_EMAIL].strip()
            await self.async_set_unique_id(user_input[CONF_EMAIL].lower())
            self._abort_if_unique_id_configured()

            try:
                await _async_validate_credentials(self.hass, user_input)
            except CleverApiError as err:
                errors["base"] = "cannot_connect"
                if err.status in (400, 401, 403):
                    errors["base"] = "invalid_auth"
            else:
                return self.async_create_entry(
                    title=f"Clever ({user_input[CONF_EMAIL]})",
                    data=user_input,
                )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_EMAIL): selector.TextSelector(
                        selector.TextSelectorConfig(
                            type=selector.TextSelectorType.EMAIL
                        )
                    ),
                    vol.Required(CONF_PASSWORD): selector.TextSelector(
                        selector.TextSelectorConfig(
                            type=selector.TextSelectorType.PASSWORD
                        )
                    ),
                    vol.Required(CONF_FIREBASE_API_KEY): selector.TextSelector(
                        selector.TextSelectorConfig(
                            type=selector.TextSelectorType.PASSWORD
                        )
                    ),
                    vol.Required(CONF_BACKEND_API_KEY): selector.TextSelector(
                        selector.TextSelectorConfig(
                            type=selector.TextSelectorType.PASSWORD
                        )
                    ),
                }
            ),
            errors=errors,
        )


async def _async_validate_credentials(
    hass: HomeAssistant, credentials: dict[str, str]
) -> None:
    """Verify credentials by fetching the user's charging profiles."""
    api = CleverApi(async_get_clientsession(hass), credentials)
    await api.async_get_profiles()
