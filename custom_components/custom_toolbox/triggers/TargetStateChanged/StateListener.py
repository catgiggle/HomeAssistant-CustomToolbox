from homeassistant.core import CALLBACK_TYPE, Context, Event, EventStateChangedData, HomeAssistant, State, callback
from homeassistant.helpers.event import async_track_same_state
from homeassistant.helpers.trigger import TriggerActionRunner

from .PeriodResolver import PeriodResolver
from .StateChecker import StateChecker


class StateListener:
    def __init__(self, hass: HomeAssistant, platform: str, state_checker: StateChecker, period_resolver: PeriodResolver, run_action: TriggerActionRunner) -> None:
        self._hass = hass
        self._platform = platform
        self._state_checker = state_checker
        self._period_resolver = period_resolver
        self._run_action = run_action
        self._unsub_track_same: dict[str, CALLBACK_TYPE] = {}

    @callback
    def handle(self, event: Event[EventStateChangedData]) -> None:
        entity_id = event.data["entity_id"]
        from_state = event.data.get("old_state")
        to_state = event.data.get("new_state")

        if clear := self._unsub_track_same.pop(entity_id, None):
            clear()

        if not self._state_checker.check(from_state, to_state):
            return

        period = self._period_resolver.resolve({
            'platform': self._platform,
            'entity_id': entity_id,
            'from_state': from_state,
            'to_state': to_state,
        })

        if period:
            @callback
            def same_state_reached() -> None:
                self._unsub_track_same.pop(entity_id, None)
                self._call_action(entity_id, from_state, to_state, event.context)

            @callback
            def check_same_state(_entity_id: str, _old_state: State | None, new_state: State | None) -> bool:
                old_value = to_state.state if to_state else None
                new_value = new_state.state if new_state else None

                return old_value == new_value

            self._unsub_track_same[entity_id] = async_track_same_state(
                self._hass,
                period,
                same_state_reached,
                check_same_state,
                entity_ids=entity_id,
            )
        else:
            self._call_action(entity_id, from_state, to_state, event.context)

    def remove(self) -> None:
        for clear in self._unsub_track_same.values():
            clear()

        self._unsub_track_same.clear()

    @callback
    def _call_action(self, entity_id: str, from_state: State | None, to_state: State | None, context: Context | None) -> None:
        self._run_action(
            {
                "platform": self._platform,
                "entity_id": entity_id,
                "from_state": from_state,
                "to_state": to_state,
            },
            f"state of {entity_id}",
            context,
        )
