import voluptuous as vol
from homeassistant.config_entries import ConfigFlow
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, TextSelectorType

from . import DOMAIN, ERRORS
from .api import Client, Unauthorized


class Flow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        return await self.form("reauth_confirm", user_input)

    async def async_step_user(self, user_input=None):
        return await self.form("user", user_input)

    async def form(self, step, data):
        errors = {}
        if data is not None:
            data["api_key"] = data["api_key"].strip()
            try:
                devices = await Client(async_get_clientsession(self.hass), data["api_key"]).devices()
            except Unauthorized:
                errors["base"] = "invalid_auth"
            except ERRORS:
                errors["base"] = "cannot_connect"
            else:
                if not devices:
                    errors["base"] = "no_devices"
                elif step == "reauth_confirm":
                    return self.async_update_reload_and_abort(self._get_reauth_entry(), data=data)
                else:
                    await self.async_set_unique_id(DOMAIN)
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(title="Polytropic", data=data)
        return self.async_show_form(step_id=step, errors=errors, data_schema=vol.Schema({
            vol.Required("api_key"): TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD)),
            vol.Required("control", default=False): bool,
        }))
