from typing import NamedTuple
from .intent import Intent


class AxisState(NamedTuple):
    value: float
    active: bool


class InputState(NamedTuple):
    axes: dict[Intent, AxisState]

    def value(self, intent: Intent) -> float:
        s = self.axes.get(intent)
        return s.value if s else 0.0

    def active(self, intent: Intent) -> bool:
        s = self.axes.get(intent)
        return s.active if s else False