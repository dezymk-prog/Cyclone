# game/logic/input_config.py — чистый Python
from dataclasses import dataclass, field
from enum import Enum, auto


class GameAction(Enum):
    FORWARD = auto()
    BACKWARD = auto()
    STRAFE_LEFT = auto()
    STRAFE_RIGHT = auto()
    YAW_LEFT = auto()
    YAW_RIGHT = auto()
    ASCEND = auto()
    DESCEND = auto()
    LAND = auto()
    WINCH_LOWER = auto()
    WINCH_RAISE = auto()
    INTERACT = auto()
    TOGGLE_MAP = auto()
    LOOK_AROUND = auto()


@dataclass(frozen=True)
class Binding:
    """Один физический источник, привязанный к действию."""
    device: str        # "key" | "mouse_button" | "mouse_axis" | "gamepad_button" | "gamepad_axis"
    code: str          # "KeyW", "Space", "button_0", "axis_1", ...
    sign: float = 1.0  # для осей: +1.0 или -1.0


@dataclass
class InputConfig:
    """Отображение игровых действий на физические источники."""
    bindings: dict[str, list[Binding]] = field(default_factory=dict)

    def bind(self, action: GameAction, *bindings: Binding) -> None:
        key = action.name  # строковое имя: "FORWARD", "ASCEND", ...
        self.bindings.setdefault(key, []).extend(bindings)

    def unbind(self, action: GameAction, binding: Binding) -> None:
        key = action.name
        if key in self.bindings:
            self.bindings[key] = [b for b in self.bindings[key] if b != binding]

    def for_action(self, action: GameAction) -> list[Binding]:
        return self.bindings.get(action.name, [])


def default_input_config() -> InputConfig:
    cfg = InputConfig()
    cfg.bind(GameAction.FORWARD, Binding("key", "KeyW"), Binding("key", "ArrowUp"))
    cfg.bind(GameAction.BACKWARD, Binding("key", "KeyS"), Binding("key", "ArrowDown"))
    cfg.bind(GameAction.STRAFE_LEFT, Binding("key", "KeyA"), Binding("key", "ArrowLeft"))
    cfg.bind(GameAction.STRAFE_RIGHT, Binding("key", "KeyD"), Binding("key", "ArrowRight"))
    cfg.bind(GameAction.YAW_LEFT, Binding("key", "KeyQ"))
    cfg.bind(GameAction.YAW_RIGHT, Binding("key", "KeyE"))
    cfg.bind(GameAction.ASCEND, Binding("key", "Space"))
    cfg.bind(GameAction.DESCEND, Binding("key", "ShiftLeft"))
    cfg.bind(GameAction.LAND, Binding("key", "ControlLeft"))
    cfg.bind(GameAction.WINCH_LOWER, Binding("key", "KeyR"))
    cfg.bind(GameAction.WINCH_RAISE, Binding("key", "KeyF"))
    cfg.bind(GameAction.INTERACT, Binding("key", "Enter"))
    cfg.bind(GameAction.TOGGLE_MAP, Binding("key", "KeyM"))
    cfg.bind(GameAction.LOOK_AROUND, Binding("key", "KeyV"))
    # Пример для геймпада (на будущее):
    # cfg.bind(GameAction.ASCEND, Binding("gamepad_button", "button_0"))
    return cfg

