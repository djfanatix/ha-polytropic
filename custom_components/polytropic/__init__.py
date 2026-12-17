"""Polytropic cloud integration."""
from datetime import timedelta
import logging
from time import monotonic

from aiohttp import ClientError
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import Client, Unauthorized, ApiError, validate

DOMAIN = "polytropic"
PLATFORMS = ["sensor", "binary_sensor", "switch", "select", "number"]
ERRORS = (ApiError, ClientError, TimeoutError, ValueError, TypeError, KeyError)


class Coordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry):
        super().__init__(hass, logging.getLogger(__name__), name=DOMAIN,
                         config_entry=entry, update_interval=timedelta(minutes=5))
        self.api = Client(async_get_clientsession(hass), entry.data["api_key"])
        self.control = entry.data["control"]
        self.devices = {}
        self.next_scan = 0

    async def _async_update_data(self):
        try:
            if monotonic() >= self.next_scan:
                self.devices = await self.api.devices()
                self.next_scan = monotonic() + 86400
            return await self.api.states()
        except Unauthorized as err:
            raise ConfigEntryAuthFailed from err
        except ERRORS as err:
            raise UpdateFailed("Polyconnect unavailable") from err

    async def change(self, uid, key, value):
        try:
            if not self.control:
                raise ApiError("Read only")
            caps = {c["parameter"]: c for c in self.devices[uid]["capabilities"]}
            validate(caps[key], self.data[uid], value)
            await self.api.write(uid, key, value)
        except Unauthorized as err:
            self.config_entry.async_start_reauth(self.hass)
            raise HomeAssistantError("Invalid key") from err
        except ApiError as err:
            await self.async_request_refresh()
            raise HomeAssistantError(str(err)) from err
        except ERRORS as err:
            raise HomeAssistantError("Command not confirmed") from err
        await self.async_request_refresh()


async def async_setup_entry(hass, entry):
    entry.runtime_data = coordinator = Coordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
