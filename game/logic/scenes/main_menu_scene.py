from ...contracts.input_state import InputState
from ...contracts.intent import Intent
from ...output.i_output_adapter import IOutputAdapter


TITLE_X = 0.5
TITLE_Y = 0.15
TITLE_SIZE = 0.08

ITEMS_X = 0.5
ITEMS_TOP_Y = 0.40
ITEMS_STEP_Y = 0.10
ITEMS_SIZE = 0.05
HIT_HALF_W = 0.20

COLOR_TITLE = (1.0, 1.0, 1.0, 1.0)
COLOR_SELECTED = (1.0, 1.0, 0.2, 1.0)
COLOR_NORMAL = (0.7, 0.7, 0.7, 1.0)


class MainMenuScene:
    """Главное меню: заголовок и список пунктов {label, event}."""

    def __init__(self, items: list[dict], title: str = "Меню") -> None:
        self.title = title
        self.items = items          # [{"label": ..., "event": ...}, ...]
        self.selected = 0
        self._prev_input_state: InputState | None = None

    def enter(self) -> None:
        self.selected = 0
        self._prev_input_state = None

    def exit(self) -> None:
        pass

    def update(self, input_state: InputState, dt: float) -> str | None:
        just_pressed = self._just_pressed(input_state)
        self._prev_input_state = input_state

        if Intent.MENU_UP in just_pressed:
            self.selected = (self.selected - 1) % len(self.items)
        elif Intent.MENU_DOWN in just_pressed:
            self.selected = (self.selected + 1) % len(self.items)
        elif Intent.MENU_SELECT in just_pressed:
            return self._on_select()
        elif Intent.POINTER_CLICK in just_pressed:
            idx = self._hit_test(input_state.pointer_x, input_state.pointer_y)
            if idx is not None:
                self.selected = idx
                return self._on_select()
        return None

    def _on_select(self) -> str | None:
        if 0 <= self.selected < len(self.items):
            return self.items[self.selected]["event"]
        return None

    def _just_pressed(self, current: InputState) -> set[Intent]:
        if self._prev_input_state is None:
            return set()
        result: set[Intent] = set()
        for intent, state in current.axes.items():
            prev = self._prev_input_state.axes.get(intent)
            prev_active = prev.active if prev is not None else False
            if state.active and not prev_active:
                result.add(intent)
        return result

    def render(self, output: IOutputAdapter, dt: float) -> None:
        output.begin_2d()
        output.draw_text(TITLE_X, TITLE_Y, self.title, TITLE_SIZE,
                         COLOR_TITLE, align="center")
        for i, item in enumerate(self.items):
            y = ITEMS_TOP_Y + i * ITEMS_STEP_Y
            color = COLOR_SELECTED if i == self.selected else COLOR_NORMAL
            output.draw_text(ITEMS_X, y, item["label"], ITEMS_SIZE,
                             color, align="center")
        output.end_2d()

    def _hit_test(self, px: float, py: float) -> int | None:
        if px < 0.0 or py < 0.0:
            return None
        for i in range(len(self.items)):
            y = ITEMS_TOP_Y + i * ITEMS_STEP_Y
            if abs(py - y) < ITEMS_STEP_Y / 2 and abs(px - ITEMS_X) < HIT_HALF_W:
                return i
        return None
