from homeassistant.components.select import SelectEntity

from .const import KINDS
from .entity import SkyEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([SkyDemo(entry.runtime_data, "demo")])


class SkyDemo(SkyEntity, SelectEntity):
    _attr_options = ["off", "all", *KINDS]

    @property
    def current_option(self) -> str:
        return self.coordinator.demo

    async def async_select_option(self, option: str) -> None:
        self.coordinator.demo = option
        self.coordinator.async_update_listeners()
