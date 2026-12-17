"""Config flow for PerfectDraft integration."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import PerfectDraftApiClient
from .const import (
    CONF_ACCESS_TOKEN,
    CONF_ID_TOKEN,
    CONF_MACHINE_ID,
    CONF_REFRESH_TOKEN,
    CONF_SCAN_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MIN_SCAN_INTERVAL,
    RECAPTCHA_DOMAIN,
)
from .exceptions import (
    AuthenticationError,
    PerfectDraftApiError,
    PerfectDraftConnectionError,
)

_LOGGER = logging.getLogger(__name__)

CONF_RECAPTCHA_TOKEN = "recaptcha_token"


class PerfectDraftConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for PerfectDraft."""

    VERSION = 1

    def __init__(self) -> None:
        self._email: str | None = None
        self._password: str | None = None

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            self._email = user_input[CONF_EMAIL]
            self._password = user_input[CONF_PASSWORD]
            return await self.async_step_token()
        return self.async_show_form(step_id="user", data_schema=vol.Schema({
            vol.Required(CONF_EMAIL): str, vol.Required(CONF_PASSWORD): str}))

    async def async_step_token(self, user_input=None):
        errors = {}
        if user_input is not None:
            client = PerfectDraftApiClient(async_get_clientsession(self.hass))
            try:
                await client.authenticate_v2(self._email, self._password,
                    user_input["verification_token"], user_input["verification_site"])
                profile = await client.get_user_profile()
                machine_id = _extract_machine_id(profile)
                if not machine_id:
                    raise AuthenticationError("No machine returned")
                await client.get_machine_details(machine_id)
            except AuthenticationError:
                _LOGGER.warning("V2 authentication or account validation rejected")
                errors["base"] = "v2_rejected"
            except (PerfectDraftApiError, PerfectDraftConnectionError):
                _LOGGER.warning("V2 API compatibility check failed")
                errors["base"] = "v2_api_failed"
            else:
                email = str(profile.get(CONF_EMAIL) or self._email).strip()
                entry_data = {CONF_EMAIL: email, CONF_ACCESS_TOKEN: client.access_token,
                    CONF_ID_TOKEN: client.id_token, CONF_REFRESH_TOKEN: client.refresh_token,
                    CONF_MACHINE_ID: machine_id, "auth_method": "v2"}
                await self.async_set_unique_id(email.lower())
                self._password = None
                if self.source == config_entries.SOURCE_REAUTH:
                    self._abort_if_unique_id_mismatch(reason="wrong_account")
                    return self.async_update_reload_and_abort(self._get_reauth_entry(), data_updates=entry_data)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=f"Perfect Draft Connect ({email})", data=entry_data)
        return self.async_show_form(step_id="token", errors=errors, data_schema=vol.Schema({
            vol.Required("verification_site", default=RECAPTCHA_DOMAIN): str, vol.Required("verification_token"): str}))

    async def async_step_reauth(
        self, entry_data: dict[str, Any]
    ) -> config_entries.ConfigFlowResult:
        """Handle re-authentication when the refresh token expires."""
        self._email = entry_data.get(CONF_EMAIL)
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Ask user to re-enter credentials for reauth."""
        errors: dict[str, str] = {}

        if user_input is not None:
            self._email = user_input[CONF_EMAIL]
            self._password = user_input[CONF_PASSWORD]
            return await self.async_step_token()

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_EMAIL, default=self._email): str,
                    vol.Required(CONF_PASSWORD): str,
                }
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> PerfectDraftOptionsFlow:
        return PerfectDraftOptionsFlow(config_entry)


class PerfectDraftOptionsFlow(config_entries.OptionsFlow):
    """Handle options for PerfectDraft (polling interval)."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        self._config_entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        if user_input is not None:
            interval = max(user_input[CONF_SCAN_INTERVAL], MIN_SCAN_INTERVAL)
            return self.async_create_entry(
                title="", data={CONF_SCAN_INTERVAL: interval}
            )

        current = self._config_entry.options.get(
            CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
        )

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_SCAN_INTERVAL, default=current): vol.All(
                        int, vol.Range(min=MIN_SCAN_INTERVAL)
                    ),
                }
            ),
        )


def _extract_machine_id(profile: dict[str, Any]) -> str | None:
    """Extract the first machine ID from the /api/me response."""
    machines = profile.get("perfectdraftMachines")
    if isinstance(machines, list) and machines:
        return str(machines[0].get("id", ""))
    return None
