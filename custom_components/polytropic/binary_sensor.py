from homeassistant.components.binary_sensor import BinarySensorEntity

from .entity import PumpEntity, entities

FIELDS = {
    "online": "Connexion",
    "isOn": "En marche",
    "isDefrosting": "Dégivrage",
    "isFlowing": "Débit eau"
}


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(entities(entry, PumpBinarySensor, FIELDS, False))


class PumpBinarySensor(PumpEntity, BinarySensorEntity):
    @property
    def is_on(self):
        return self.value
