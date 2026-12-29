from homeassistant.components.switch import SwitchEntity
from homeassistant.helpers.restore_state import RestoreEntity

from .entity import SkyEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([SkySwitch(entry.runtime_data, "show")])


class SkySwitch(SkyEntity, SwitchEntity, RestoreEntity):
    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if (last := await self.async_get_last_state()) and last.state == "off":
            self._set(False)

    @property
    def is_on(self) -> bool:
        return self.coordinator.enabled

    def _set(self, value: bool) -> None:
        self.coordinator.enabled = value
        self.coordinator.async_update_listeners()

    async def async_turn_on(self, **kwargs) -> None:
        self._set(True)

    async def async_turn_off(self, **kwargs) -> None:
        self._set(False)
