from homeassistant.components.binary_sensor import BinarySensorEntity

from .entity import PumpEntity, entities

FIELDS = {
    "winter": "Hivernage",
    "expiryWarning": "Clé à renouveler",
    "fault": "Défaut PAC",
    "recent": "Données récentes",
    "online": "Connexion",
    "isOn": "En marche",
    "isDefrosting": "Dégivrage",
    "isFlowing": "Débit eau"
}


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(entities(entry, PumpBinarySensor, FIELDS, False))


class PumpBinarySensor(PumpEntity, BinarySensorEntity):
    @property
    def device_class(self):
        if self.key in ("fault", "expiryWarning"):
            return "problem"
        return "connectivity" if self.key == "online" else None

    @property
    def is_on(self):
        return self.value
