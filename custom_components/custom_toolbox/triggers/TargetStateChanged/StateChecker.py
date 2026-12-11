from homeassistant.core import State
from homeassistant.helpers import config_validation


class StateChecker:
    _from: list[str] | None
    _not_from: list[str] | None
    _to: list[str] | None
    _not_to: list[str] | None

    def __init__(self, values_from: str | list[str] | None, values_not_from: str | list[str] | None, values_to: str | list[str] | None, values_not_to: str | list[str] | None) -> None:
        self._from = config_validation.ensure_list(values_from) if values_from else None
        self._not_from = config_validation.ensure_list(values_not_from) if values_not_from else None
        self._to = config_validation.ensure_list(values_to) if values_to else None
        self._not_to = config_validation.ensure_list(values_not_to) if values_not_to else None

    def check(self, from_state: State | None, to_state: State | None) -> bool:
        from_value = getattr(from_state, "state", from_state)
        to_value = getattr(to_state, "state", to_state)

        if from_value == to_value:
            return False

        if self._from is not None and from_value not in self._from:
            return False

        if self._not_from is not None and from_value in self._not_from:
            return False

        if self._to is not None and to_value not in self._to:
            return False

        if self._not_to is not None and to_value in self._not_to:
            return False

        return True
