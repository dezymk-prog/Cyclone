from browser import window, document
from game.logic.i_input_source import IInputSource


class WebInputSource:
    """Собирает физические коды и оси из DOM. Не знает про Intent."""

    def __init__(self) -> None:
        self._keys: set[str] = set()
        self._mouse_buttons: set[str] = set()
        self._touch_codes: set[str] = set()
        self._mouse_dx: float = 0.0
        self._mouse_dy: float = 0.0
        self._pointer_x: float = -1.0
        self._pointer_y: float = -1.0

        canvas = document["renderCanvas"]

        document.bind("keydown", self._on_keydown)
        document.bind("keyup", self._on_keyup)
        document.bind("mousemove", self._on_mousemove)
        document.bind("pointerdown", self._on_mousedown)
        document.bind("pointerup", self._on_mouseup)
        document.bind("touchstart", self._on_touchstart)
        document.bind("touchend", self._on_touchend)
        document.bind("touchmove", self._on_touchmove)

    # --- клавиатура ---
    def _on_keydown(self, ev) -> None:
        code = (getattr(ev, "code", "") or getattr(ev, "key", "")).lower()
        self._keys.add(code)

    def _on_keyup(self, ev) -> None:
        code = (getattr(ev, "code", "") or getattr(ev, "key", "")).lower()
        self._keys.discard(code)

    # --- мышь ---
    def _on_mousemove(self, ev) -> None:
        self._mouse_dx += float(getattr(ev, "movementX", 0.0) or 0.0)
        self._mouse_dy += float(getattr(ev, "movementY", 0.0) or 0.0)
        self._update_pointer(
            float(getattr(ev, "clientX", 0.0) or 0.0),
            float(getattr(ev, "clientY", 0.0) or 0.0),
        )

    def _on_mousedown(self, ev):
        btn = int(getattr(ev, "button", 0))
        code = f"mouse_button_{btn}"
        self._mouse_buttons.add(code)
        print("mousedown:", code)

    def _on_mouseup(self, ev) -> None:
        btn = int(getattr(ev, "button", 0))
        self._mouse_buttons.discard(f"mouse_button_{btn}")

    # --- тач ---
    def _on_touchstart(self, ev) -> None:
        touches = getattr(ev, "touches", [])
        if len(touches) > 0:
            t = touches[0]
            self._touch_codes.add("touch_0")
            self._update_pointer(
                float(getattr(t, "clientX", 0.0) or 0.0),
                float(getattr(t, "clientY", 0.0) or 0.0),
            )
        ev.preventDefault()

    def _on_touchend(self, ev) -> None:
        touches = getattr(ev, "touches", [])
        if len(touches) == 0:
            self._touch_codes.discard("touch_0")

    def _on_touchmove(self, ev) -> None:
        touches = getattr(ev, "touches", [])
        if len(touches) > 0:
            t = touches[0]
            self._update_pointer(
                float(getattr(t, "clientX", 0.0) or 0.0),
                float(getattr(t, "clientY", 0.0) or 0.0),
            )

    # --- общее ---
    def _update_pointer(self, cx: float, cy: float) -> None:
        w = float(window.innerWidth or 1.0)
        h = float(window.innerHeight or 1.0)
        self._pointer_x = cx / w
        self._pointer_y = cy / h

    def get_active_codes(self) -> set[str]:
        codes = set(self._keys)
        codes |= self._mouse_buttons
        codes |= self._touch_codes
        return codes

    def get_axis_values(self) -> dict[str, float]:
        axes = {"x": self._mouse_dx, "y": self._mouse_dy}
        self._mouse_dx = 0.0
        self._mouse_dy = 0.0
        return axes

    def get_pointer_position(self) -> tuple[float, float]:
        return (self._pointer_x, self._pointer_y)
