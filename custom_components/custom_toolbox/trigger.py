from homeassistant.core import HomeAssistant
from homeassistant.helpers.trigger import Trigger

from .triggers.TargetStateChanged.TriggerDefinition import TriggerDefinition as TargetStateChangedTrigger


async def async_get_triggers(_hass: HomeAssistant) -> dict[str, type[Trigger]]:
    return {
        "target_state_changed": TargetStateChangedTrigger,
    }
