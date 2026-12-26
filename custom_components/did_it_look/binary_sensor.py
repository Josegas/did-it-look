"""On when the last answer said something about the house that was not read."""
from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.core import callback

from . import EVENT_ANSWER


async def async_setup_platform(hass, config, async_add_entities, discovery_info=None):
    async_add_entities([AnsweredWithoutLooking()])


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([AnsweredWithoutLooking()])


class AnsweredWithoutLooking(BinarySensorEntity):
    _attr_name = "Answered without looking"
    _attr_unique_id = "did_it_look_answered_without_looking"
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_should_poll = False
    _attr_is_on = False

    async def async_added_to_hass(self):
        self.async_on_remove(self.hass.bus.async_listen(EVENT_ANSWER, self._answered))

    @callback
    def _answered(self, event):
        self._attr_is_on = event.data["looked"] is False
        self._attr_extra_state_attributes = {k: event.data.get(k) for k in ("said", "devices", "made_up", "says_it_looked", "answered_by", "trace_id")}
        self.async_write_ha_state()
