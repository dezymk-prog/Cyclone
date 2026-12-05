from typing import NamedTuple
from .intent import Intent


class AxisState(NamedTuple):
    value: float
    active: bool


class InputState(NamedTuple):
    axes: dict[Intent, AxisState]
    pointer_x: float = -1.0   # нормализованные 0..1, -1 если нет указателя
    pointer_y: float = -1.0

    def value(self, intent: Intent) -> float:
        s = self.axes.get(intent)
        return s.value if s else 0.0

    def active(self, intent: Intent) -> bool:
        s = self.axes.get(intent)
        return s.active if s else False