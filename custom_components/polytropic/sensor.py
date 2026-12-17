from homeassistant.const import EntityCategory
from homeassistant.components.sensor import SensorEntity
from .entity import PumpEntity, entities
from .readings import parse

FIELDS = {
    "waterInTemperature": "Entrée eau",
    "waterOutTemperature": "Sortie eau",
    "ambientTemperature": "Air extérieur",
    "targetTemperature": "Consigne",
    "activeAlarmCount": "Alarmes actives",
    "mode": "Mode",
    "powerMode": "Régulation",
    "solarLowThreshold": "Seuil solaire bas",
    "solarHighThreshold": "Seuil solaire haut",
    "lastReading": "Dernière mesure",
    "lastwaterInTemperature": "Dernière entrée eau",
    "lastwaterOutTemperature": "Dernière sortie eau",
    "lastambientTemperature": "Dernier air extérieur",
    "lasttargetTemperature": "Dernière consigne",
    "keyExpiresAt": "Expiration de la clé",
    "apiUsed": "Lectures API utilisées",
    "apiRemaining": "Lectures API restantes",
    "apiLimit": "Plafond quotidien API",
}


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(entities(entry, PumpSensor, FIELDS))


class PumpSensor(PumpEntity, SensorEntity):
    def __init__(self, *args):
        super().__init__(*args)
        if self.key in ("mode", "powerMode") and self.cap and self.cap.get("values"):
            self._attr_device_class = "enum"
        if self.key in ("lastReading", "keyExpiresAt"):
            self._attr_device_class = "timestamp"
        if self.key.startswith(("api", "last")) or self.key == "keyExpiresAt":
            self._attr_entity_category = EntityCategory.DIAGNOSTIC
        if self.key.startswith("api"):
            self._attr_icon = "mdi:api"

    @property
    def native_value(self):
        if self.key in ("lastReading", "keyExpiresAt"):
            return parse(self.value)
        return self.value
