"""Pool thermostat. The API reports power, not compressor activity."""
from homeassistant.components.climate import ClimateEntity, ClimateEntityFeature, HVACMode
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.exceptions import HomeAssistantError

from .entity import PumpEntity

MODES = {"heating": HVACMode.HEAT, "cooling": HVACMode.COOL, "auto": HVACMode.AUTO}
REVERSE = {v: k for k, v in MODES.items()}


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    if not coordinator.control:
        return
    pumps = []
    for device in coordinator.devices.values():
        caps = {c["parameter"]: c for c in device["capabilities"]}
        if {"mode", "isOn", "targetTemperature"} <= caps.keys():
            pumps.append(Thermostat(coordinator, device, caps))
    async_add_entities(pumps)


class Thermostat(PumpEntity, ClimateEntity):
    _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_supported_features = (ClimateEntityFeature.TARGET_TEMPERATURE |
                                ClimateEntityFeature.TURN_ON | ClimateEntityFeature.TURN_OFF)

    def __init__(self, coordinator, device, caps):
        super().__init__(coordinator, device, "thermostat", "Thermostat", None)
        bounds = caps["targetTemperature"]
        self._attr_min_temp = bounds["min"]
        self._attr_max_temp = bounds["max"]
        self._attr_target_temperature_step = bounds["step"]
        self._attr_hvac_modes = [HVACMode.OFF] + [
            MODES[m] for m in caps["mode"]["values"] if m in MODES]

    @property
    def current_temperature(self):
        return self.coordinator.data.get(self.uid, {}).get("waterInTemperature")

    @property
    def target_temperature(self):
        return self.coordinator.data.get(self.uid, {}).get("targetTemperature")

    @property
    def hvac_mode(self):
        state = self.coordinator.data.get(self.uid, {})
        if state.get("isOn") is False:
            return HVACMode.OFF
        return MODES.get(state.get("mode")) if state.get("isOn") else None

    def _mode_changes(self, mode):
        if mode not in self.hvac_modes:
            raise HomeAssistantError("Mode non pris en charge")
        if mode == HVACMode.OFF:
            return {"isOn": False}
        return {"isOn": True, "mode": REVERSE[mode]}

    async def async_set_temperature(self, **kwargs):
        changes = {"targetTemperature": kwargs[ATTR_TEMPERATURE]}
        if kwargs.get("hvac_mode") is not None:
            changes.update(self._mode_changes(kwargs["hvac_mode"]))
        await self.coordinator.command(self.uid, changes)

    async def async_set_hvac_mode(self, hvac_mode):
        await self.coordinator.command(self.uid, self._mode_changes(hvac_mode))

    async def async_turn_on(self):
        await self.coordinator.change(self.uid, "isOn", True)

    async def async_turn_off(self):
        await self.coordinator.change(self.uid, "isOn", False)
