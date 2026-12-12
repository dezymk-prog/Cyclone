# game/logic/input_config.py — чистый Python
from dataclasses import dataclass, field
from ..contracts.intent import Intent


@dataclass(frozen=True)
class Binding:
    """Один физический источник, привязанный к намерению."""
    device: str        # "key" | "mouse_button" | "mouse_axis" | "gamepad_button" | "gamepad_axis"
    code: str          # "KeyW", "Space", "button_0", "axis_1", ...
    sign: float = 1.0  # для осей: +1.0 или -1.0


@dataclass
class InputConfig:
    """Отображение намерений на физические источники."""
    bindings: dict[str, list[Binding]] = field(default_factory=dict)

    def bind(self, intent: Intent, *bindings: Binding) -> None:
        key = intent.name
        self.bindings.setdefault(key, []).extend(bindings)

    def unbind(self, intent: Intent, binding: Binding) -> None:
        key = intent.name
        if key in self.bindings:
            self.bindings[key] = [b for b in self.bindings[key] if b != binding]

    def for_intent(self, intent: Intent) -> list[Binding]:
        return self.bindings.get(intent.name, [])


def default_game_input_config() -> InputConfig:
    cfg = InputConfig()
    cfg.bind(Intent.FORWARD, Binding("key", "KeyW"), Binding("key", "ArrowUp"))
    cfg.bind(Intent.BACKWARD, Binding("key", "KeyS"), Binding("key", "ArrowDown"))
    cfg.bind(Intent.STRAFE_LEFT, Binding("key", "KeyA"), Binding("key", "ArrowLeft"))
    cfg.bind(Intent.STRAFE_RIGHT, Binding("key", "KeyD"), Binding("key", "ArrowRight"))
    cfg.bind(Intent.YAW_LEFT, Binding("key", "KeyQ"))
    cfg.bind(Intent.YAW_RIGHT, Binding("key", "KeyE"))
    cfg.bind(Intent.ASCEND, Binding("key", "Space"))
    cfg.bind(Intent.DESCEND, Binding("key", "ShiftLeft"))
    cfg.bind(Intent.LAND, Binding("key", "KeyC"))
    cfg.bind(Intent.WINCH_LOWER, Binding("key", "KeyR"))
    cfg.bind(Intent.WINCH_RAISE, Binding("key", "KeyF"))
    cfg.bind(Intent.INTERACT, Binding("key", "Enter"))
    cfg.bind(Intent.TOGGLE_MAP, Binding("key", "KeyM"))
    cfg.bind(Intent.LOOK_AROUND, Binding("key", "KeyV"))
    cfg.bind(Intent.TOGGLE_MOUSE_CAPTURE, Binding("key", "KeyT"))
    return cfg


def default_menu_input_config() -> InputConfig:
    """Меню: привязки фиксированы, не переназначаются."""
    cfg = InputConfig()
    cfg.bind(Intent.MENU_UP, Binding("key", "KeyW"), Binding("key", "ArrowUp"))
    cfg.bind(Intent.MENU_DOWN, Binding("key", "KeyS"), Binding("key", "ArrowDown"))
    cfg.bind(Intent.MENU_LEFT, Binding("key", "KeyA"), Binding("key", "ArrowLeft"))
    cfg.bind(Intent.MENU_RIGHT, Binding("key", "KeyD"), Binding("key", "ArrowRight"))
    cfg.bind(Intent.MENU_SELECT, Binding("key", "Enter"), Binding("key", "Space"))
    cfg.bind(Intent.MENU_BACK, Binding("key", "Escape"))
    cfg.bind(Intent.POINTER_CLICK,
             Binding("mouse_button", "mouse_button_0"),
             Binding("touch", "touch_0"),
             Binding("gamepad_button", "gamepad_button_0"),
             Binding("key", "Enter"))
    return cfg
