from homeassistant.components.select import SelectEntity

from .entity import PumpEntity, entities

FIELDS = {
    "mode": "Mode",
    "powerMode": "Régulation"
}


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(entities(entry, PumpSelect, FIELDS, True))
    async_add_entities(entities(entry, Period, {"period": "Période du graphique"}))


class PumpSelect(PumpEntity, SelectEntity):
    @property
    def current_option(self):
        return self.value if self.value in self.options else None

    async def async_select_option(self, option):
        await self.send(option)



class Period(PumpEntity, SelectEntity):
    """Local UI choice. Never calls Polyconnect."""
    _attr_options = ["24 h", "7 d", "14 d"]
    _attr_current_option = "24 h"
    _attr_icon = "mdi:calendar-range"

    @property
    def available(self):
        return self.uid in self.coordinator.devices

    async def async_select_option(self, option):
        if option in self.options:
            self._attr_current_option = option
            self.async_write_ha_state()
