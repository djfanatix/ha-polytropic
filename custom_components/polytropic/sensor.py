from homeassistant.components.sensor import SensorEntity

from .entity import PumpEntity, entities

FIELDS = {
    "targetTemperature": "Consigne",
    "solarLowThreshold": "Seuil solaire bas",
    "solarHighThreshold": "Seuil solaire haut",
    "mode": "Mode",
    "powerMode": "Régulation",
    "waterInTemperature": "Entrée eau",
    "waterOutTemperature": "Sortie eau",
    "ambientTemperature": "Air extérieur",
    "activeAlarmCount": "Alarmes actives"
}


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(entities(entry, PumpSensor, FIELDS, False))


class PumpSensor(PumpEntity, SensorEntity):
    @property
    def native_value(self):
        return self.value
