"""Polytropic cloud integration."""
from pathlib import Path
from homeassistant.components import frontend
from homeassistant.components.http import StaticPathConfig
from datetime import timedelta
import asyncio
from homeassistant.core import SupportsResponse
import voluptuous as vol
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.storage import Store
from homeassistant.config_entries import ConfigEntryState
from .dashboard import build_dashboard
from .premium import present
from .readings import expiry_warning
from .readings import merge_readings, quota_fields, fresh
import logging
from time import monotonic

from aiohttp import ClientError
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import Client, Unauthorized, ApiError, validate

DOMAIN = "polytropic"
PLATFORMS = ["sensor", "binary_sensor", "switch", "select", "number", "climate"]
ERRORS = (ApiError, ClientError, TimeoutError, ValueError, TypeError, KeyError)


class Coordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry):
        self.winter = entry.options.get("winter", False)
        super().__init__(hass, logging.getLogger(__name__), name=DOMAIN,
                         config_entry=entry, update_interval=timedelta(minutes=60 if self.winter else 5))
        self.api = Client(async_get_clientsession(hass), entry.data["api_key"])
        self.control = entry.options.get("control", entry.data["control"])
        self.store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.readings")
        self.cache = None
        self.quota = {}
        self.next_quota = 0
        self.command_lock = asyncio.Lock()
        self.devices = {}
        self.next_scan = 0

    async def _async_update_data(self):
        try:
            if monotonic() >= self.next_scan:
                self.devices = await self.api.devices()
                self.next_scan = monotonic() + 86400
            if self.cache is None:
                self.cache = await self.store.async_load() or {}
            if monotonic() >= self.next_quota:
                self.next_quota = monotonic() + 1800
                try:
                    self.quota = quota_fields(await self.api.call("quota"))
                except Unauthorized:
                    raise
                except ERRORS:
                    self.quota = {}
            states = await self.api.states()
            data, cache = merge_readings(states, self.devices, self.cache, self.quota)
            for state in data.values():
                state["winter"] = self.winter
                state["recent"] = state["recent"] and not self.winter
                state["expiryWarning"] = expiry_warning(state.get("keyExpiresAt"))
                count = state.get("activeAlarmCount")
                state["fault"] = count > 0 if state["recent"] and isinstance(count, int) else None
            if cache != self.cache:
                self.cache = cache
                self.store.async_delay_save(lambda: self.cache, 10)
            return data
        except Unauthorized as err:
            raise ConfigEntryAuthFailed from err
        except ERRORS as err:
            raise UpdateFailed("Polyconnect unavailable") from err

    async def change(self, uid, key, value):
        await self.command(uid, {key: value})

    async def command(self, uid, changes):
        async with self.command_lock:
            await self._command(uid, changes)

    async def _command(self, uid, changes):
        if self.winter:
            raise HomeAssistantError("Winter mode / Hivernage")
        try:
            if not self.control:
                raise ApiError("Read only")
            caps = {c["parameter"]: c for c in self.devices[uid]["capabilities"]}
            if not self.last_update_success or not fresh(self.data[uid]):
                raise ApiError("Données hors ligne ou anciennes")
            for key, value in changes.items():
                validate(caps[key], self.data[uid], value)
            await self.api.write(uid, changes)
        except Unauthorized as err:
            self.config_entry.async_start_reauth(self.hass)
            raise HomeAssistantError("Invalid key") from err
        except ApiError as err:
            await self.async_request_refresh()
            raise HomeAssistantError(str(err)) from err
        except ERRORS as err:
            raise HomeAssistantError("Command not confirmed") from err
        self.next_quota = 0
        await self.async_request_refresh()


async def async_setup(hass, config):
    # Only serve the bundled component, without credentials or device data.
    url = "/polytropic-ui/scene-0.4.0.js"
    await hass.http.async_register_static_paths([
        StaticPathConfig(url, str(Path(__file__).with_name("scene.js")), False)
    ])
    frontend.add_extra_js_url(hass, url)

    async def dashboard(call):
        registry = er.async_get(hass)
        pumps = []
        for entry in hass.config_entries.async_entries(DOMAIN):
            if entry.state != ConfigEntryState.LOADED:
                continue
            for uid in entry.runtime_data.devices:
                ids = {}
                for item in er.async_entries_for_config_entry(registry, entry.entry_id):
                    if item.disabled_by is None and item.unique_id.startswith(uid + "_"):
                        field = item.unique_id[len(uid) + 1:]
                        ids[item.entity_id.split(".")[0] + "." + field] = item.entity_id
                if ids:
                    pumps.append(ids)
        if not pumps:
            raise HomeAssistantError("Aucune PAC chargée")
        config = build_dashboard(pumps)
        return present(
            config, pumps, premium=call.service == "dashboard_premium",
            language=call.data.get("language", "fr"),
            animated_scene=call.data.get("animated_scene", False),
        )

    for name in ("dashboard", "dashboard_premium"):
        fields = {vol.Optional("language", default="fr"): vol.In(["fr", "en"])}
        if name == "dashboard_premium":
            fields[vol.Optional("animated_scene", default=False)] = bool
        hass.services.async_register(
            DOMAIN, name, dashboard, schema=vol.Schema(fields),
            supports_response=SupportsResponse.ONLY,
        )
    return True


async def async_setup_entry(hass, entry):
    entry.runtime_data = coordinator = Coordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
