from homeassistant.components.binary_sensor import BinarySensorEntity

from .const import KINDS
from .entity import SkyEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(SkyBinarySensor(entry.runtime_data, kind) for kind in KINDS)


class SkyBinarySensor(SkyEntity, BinarySensorEntity):
    @property
    def is_on(self) -> bool:
        return self._attr_translation_key in (self.coordinator.data or set())
