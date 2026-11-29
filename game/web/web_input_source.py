# game/web/web_input_source.py — веб-адаптер источника физических сигналов
from browser import document
from game.logic.i_input_source import IInputSource


class WebInputSource:
    """Собирает физические коды и оси из DOM. Не знает про Intent."""

    def __init__(self) -> None:
        self._keys: set[str] = set()
        self._mouse_dx: float = 0.0
        self._mouse_dy: float = 0.0
        self._mouse_buttons: set[str] = set()
        document.bind("keydown", self._on_keydown)
        document.bind("keyup", self._on_keyup)
        document.bind("mousemove", self._on_mousemove)
        document.bind("mousedown", self._on_mousedown)
        document.bind("mouseup", self._on_mouseup)

    def _on_keydown(self, ev) -> None:
        code = (getattr(ev, "code", "") or getattr(ev, "key", "")).lower()
        self._keys.add(code)

    def _on_keyup(self, ev) -> None:
        code = (getattr(ev, "code", "") or getattr(ev, "key", "")).lower()
        self._keys.discard(code)

    def _on_mousemove(self, ev) -> None:
        self._mouse_dx += float(getattr(ev, "movementX", 0.0) or 0.0)
        self._mouse_dy += float(getattr(ev, "movementY", 0.0) or 0.0)

    def _on_mousedown(self, ev) -> None:
        self._mouse_buttons.add(f"button_{int(getattr(ev, 'button', 0))}")

    def _on_mouseup(self, ev) -> None:
        self._mouse_buttons.discard(f"button_{int(getattr(ev, 'button', 0))}")

    def get_active_codes(self) -> set[str]:
        codes = set(self._keys)
        codes |= self._mouse_buttons
        return codes

    def get_axis_values(self) -> dict[str, float]:
        # Оси мыши: 'x' и 'y'. Сбрасываются после чтения.
        axes = {"x": self._mouse_dx, "y": self._mouse_dy}
        self._mouse_dx = 0.0
        self._mouse_dy = 0.0
        return axes
