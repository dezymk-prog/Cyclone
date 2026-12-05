from ..input_state import InputState
from ..intent import Intent
from ..i_output_adapter import IOutputAdapter


# --- Пропорции отрисовки (нормализованные координаты 0..1, y=0 — верх) ---
TITLE_X = 0.5
TITLE_Y = 0.15
TITLE_SIZE = 0.08

ITEMS_X = 0.5
ITEMS_TOP_Y = 0.40
ITEMS_STEP_Y = 0.10
ITEMS_SIZE = 0.05

COLOR_TITLE = (1.0, 1.0, 1.0, 1.0)
COLOR_SELECTED = (1.0, 1.0, 0.2, 1.0)
COLOR_NORMAL = (0.7, 0.7, 0.7, 1.0)


class MainMenuScene:
    """Главное меню: заголовок и список пунктов. Навигация и выбор."""

    def __init__(self, items: list[str], title: str = "Эвакуация") -> None:
        self.title = title
        self.items = items
        self.selected = 0
        self._prev_input_state: InputState | None = None

    # --- жизненный цикл ---
    def enter(self) -> None:
        self.selected = 0
        self._prev_input_state = None

    def exit(self) -> None:
        pass

    # --- обновление ---
    def update(self, input_state, dt) -> str | None:
        just_pressed = self._just_pressed(input_state)

        if just_pressed:
            print("just_pressed:", [i.name for i in just_pressed], "pointer:", input_state.pointer_x,
                  input_state.pointer_y)

        self._prev_input_state = input_state

        if Intent.MENU_UP in just_pressed:
            self.selected = (self.selected - 1) % len(self.items)
        elif Intent.MENU_DOWN in just_pressed:
            self.selected = (self.selected + 1) % len(self.items)
        elif Intent.MENU_SELECT in just_pressed:
            return self._on_select()
        elif Intent.POINTER_CLICK in just_pressed:
            idx = self._hit_test(input_state.pointer_y)
            if idx is not None:
                self.selected = idx
                return self._on_select()
        return None

    def _on_select(self) -> str | None:
        """Временно: события по индексу. Позже — из сценария."""
        if self.selected == 0:
            return "play_selected"
        elif self.selected == 1:
            return "settings_selected"
        elif self.selected == 2:
            return "quit_selected"
        return None

    def _just_pressed(self, current: InputState) -> set[Intent]:
        """Намерения, которые только что стали активными. На старте — пусто."""
        if self._prev_input_state is None:
            return set()
        result: set[Intent] = set()
        for intent, state in current.axes.items():
            prev = self._prev_input_state.axes.get(intent)
            prev_active = prev.active if prev is not None else False
            if state.active and not prev_active:
                result.add(intent)
        return result

    # --- отрисовка ---
    def render(self, output: IOutputAdapter, dt: float) -> None:
        output.begin_2d()
        output.draw_text(TITLE_X, TITLE_Y, self.title, TITLE_SIZE, COLOR_TITLE)
        for i, item in enumerate(self.items):
            y = ITEMS_TOP_Y + i * ITEMS_STEP_Y
            color = COLOR_SELECTED if i == self.selected else COLOR_NORMAL
            output.draw_text(ITEMS_X, y, item, ITEMS_SIZE, color)
        output.end_2d()

    def _hit_test(self, py: float) -> int | None:
        if py < 0.0:
            return None
        for i in range(len(self.items)):
            y = ITEMS_TOP_Y + i * ITEMS_STEP_Y
            if abs(py - y) < ITEMS_STEP_Y / 2:
                return i
        return None
