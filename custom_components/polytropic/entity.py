from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import DOMAIN
from .readings import fresh


class PumpEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, device, key, name, cap):
        super().__init__(coordinator)
        self.uid = device["id"]
        self.key = key
        self._attr_unique_id = f"{self.uid}_{key}"
        self._attr_translation_key = key.lower()
        self._attr_device_info = {
            "identifiers": {(DOMAIN, self.uid)},
            "manufacturer": "Polytropic",
            "model": device["model"],
            "name": device.get("name") or device.get("serialNumber") or "Polytropic",
        }
        self.cap = cap
        if cap and cap["type"] == "enum":
            self._attr_options = cap["values"]
        if cap and cap["type"] == "number":
            self._attr_native_min_value = cap["min"]
            self._attr_native_max_value = cap["max"]
            self._attr_native_step = cap["step"]
        if key.endswith(("Temperature", "Threshold")):
            self._attr_native_unit_of_measurement = "°C"
            self._attr_device_class = "temperature"

    @property
    def available(self):
        state = self.coordinator.data.get(self.uid, {})
        return (super().available and self.uid in self.coordinator.devices and bool(state)
                and (self.key in ("online", "recent", "keyExpiresAt", "winter", "expiryWarning")
                     or self.key.startswith(("last", "api")) or (not self.coordinator.winter and fresh(state))))

    @property
    def value(self):
        return self.coordinator.data.get(self.uid, {}).get(self.key)

    async def send(self, value):
        await self.coordinator.change(self.uid, self.key, value)


def entities(entry, cls, fields, writable=False):
    coordinator = entry.runtime_data
    for device in coordinator.devices.values():
        caps = {cap["parameter"]: cap for cap in device["capabilities"]}
        for key, name in fields.items():
            if writable and (not coordinator.control or key not in caps):
                continue
            if key.startswith("solar") and key not in caps:
                continue
            yield cls(coordinator, device, key, name, caps.get(key))
