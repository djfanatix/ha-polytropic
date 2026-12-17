from homeassistant.components.switch import SwitchEntity

from .entity import PumpEntity, entities

FIELDS = {
    "isOn": "Marche / arrêt"
}


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(entities(entry, PumpSwitch, FIELDS, True))


class PumpSwitch(PumpEntity, SwitchEntity):
    @property
    def is_on(self):
        return self.value

    async def async_turn_on(self, **kwargs):
        await self.send(True)

    async def async_turn_off(self, **kwargs):
        await self.send(False)
