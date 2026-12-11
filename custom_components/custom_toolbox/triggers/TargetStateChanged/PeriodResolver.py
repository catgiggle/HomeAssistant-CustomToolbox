from datetime import timedelta

from homeassistant.helpers import config_validation, template


class PeriodResolver:
    _period: timedelta | None

    def __init__(self, period: timedelta | None) -> None:
        self._period = period

    def resolve(self, variables: dict) -> timedelta | None:
        return None if not self._period else config_validation.positive_time_period(
            template.render_complex(
                self._period,
                {
                    "trigger": variables
                },
            )
        )
