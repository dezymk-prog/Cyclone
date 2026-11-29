from dataclasses import dataclass, field
from .intent import Intent


@dataclass(frozen=True)
class InputState:
    """Результат опроса источников ввода с учётом InputConfig."""
    active: set[Intent] = field(default_factory=set)
    axes: dict[Intent, float] = field(default_factory=dict)

    def is_active(self, intent: Intent) -> bool:
        return intent in self.active

    def axis(self, intent: Intent) -> float:
        return self.axes.get(intent, 0.0)
