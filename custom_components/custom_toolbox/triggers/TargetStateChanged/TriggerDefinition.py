from typing import Any

import probatio
from homeassistant.const import CONF_OPTIONS, CONF_TARGET
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers import config_validation
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.target import TargetSelection, async_extract_referenced_entity_ids
from homeassistant.helpers.trigger import Trigger, TriggerActionRunner, TriggerConfig, TriggerNotTriggeredReporter
from homeassistant.helpers.typing import ConfigType

from .Constants import Constants
from .PeriodResolver import PeriodResolver
from .StateChecker import StateChecker
from .StateListener import StateListener


class TriggerDefinition(Trigger):
    _hass: HomeAssistant
    _key: str
    _target: dict[str, Any]
    _options: dict[str, Any]

    def __init__(self, hass: HomeAssistant, config: TriggerConfig) -> None:
        super().__init__(hass, config)
        self._hass = hass
        self._key = config.key
        self._target = config.target or {}
        self._options = config.options or {}

    @staticmethod
    async def async_validate_config(hass: HomeAssistant, config: ConfigType) -> ConfigType:
        return probatio.Schema(
            {
                probatio.Required(CONF_TARGET): config_validation.TARGET_FIELDS,
                probatio.Optional(CONF_OPTIONS): probatio.Schema(
                    {
                        probatio.Exclusive(Constants.CONF_FROM, Constants.CONF_FROM): probatio.Any(None, config_validation.string, [config_validation.string]),
                        probatio.Exclusive(Constants.CONF_NOT_FROM, Constants.CONF_FROM): probatio.Any(None, config_validation.string, [config_validation.string]),
                        probatio.Exclusive(Constants.CONF_TO, Constants.CONF_TO): probatio.Any(None, config_validation.string, [config_validation.string]),
                        probatio.Exclusive(Constants.CONF_NOT_TO, Constants.CONF_TO): probatio.Any(None, config_validation.string, [config_validation.string]),
                        probatio.Optional(Constants.CONF_FOR): config_validation.positive_time_period_template,
                    }
                ),
            },
            extra=probatio.PREVENT_EXTRA,
        )(config)

    async def async_attach_runner(self, run_action: TriggerActionRunner, did_not_trigger: TriggerNotTriggeredReporter | None = None) -> CALLBACK_TYPE:
        listener = StateListener(
            self._hass,
            self._key,
            StateChecker(
                self._options.get(Constants.CONF_FROM),
                self._options.get(Constants.CONF_NOT_FROM),
                self._options.get(Constants.CONF_TO),
                self._options.get(Constants.CONF_NOT_TO),
            ),
            PeriodResolver(
                self._options.get(Constants.CONF_FOR),
            ),
            run_action,
        )

        unsub = async_track_state_change_event(
            self._hass,
            self._resolve_entities(),
            listener.handle,
        )

        @callback
        def async_remove() -> None:
            unsub()
            listener.remove()

        return async_remove

    def _resolve_entities(self) -> set[str]:
        selected = async_extract_referenced_entity_ids(
            self._hass,
            TargetSelection(self._target),
        )

        return selected.referenced | selected.indirectly_referenced
