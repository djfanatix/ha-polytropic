from homeassistant.components.select import SelectEntity

from .entity import PumpEntity, entities

FIELDS = {
    "mode": "Mode",
    "powerMode": "Régulation"
}


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(entities(entry, PumpSelect, FIELDS, True))


class PumpSelect(PumpEntity, SelectEntity):
    @property
    def current_option(self):
        return self.value if self.value in self.options else None

    async def async_select_option(self, option):
        await self.send(option)
