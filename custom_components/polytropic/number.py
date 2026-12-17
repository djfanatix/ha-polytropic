from homeassistant.components.number import NumberEntity

from .entity import PumpEntity, entities

FIELDS = {
    "targetTemperature": "Consigne",
    "solarLowThreshold": "Seuil solaire bas",
    "solarHighThreshold": "Seuil solaire haut"
}


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(entities(entry, PumpNumber, FIELDS, True))


class PumpNumber(PumpEntity, NumberEntity):
    @property
    def native_value(self):
        return self.value

    async def async_set_native_value(self, value):
        await self.send(value)
