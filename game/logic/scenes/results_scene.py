from ..game_state import GameState, GameOutcome, ScientistState, EquipmentState
from ...contracts.input_state import InputState
from ...contracts.intent import Intent
from ...output.i_output_adapter import IOutputAdapter


# --- Пропорции (нормализованные координаты 0..1, y=0 — верх) ---
TITLE_X = 0.5
TITLE_Y = 0.10
TITLE_SIZE = 0.08

LINE_X = 0.5
LINE_TOP_Y = 0.30
LINE_STEP_Y = 0.07
LINE_SIZE = 0.04

BUTTON_X = 0.5
BUTTON_Y = 0.85
BUTTON_SIZE = 0.05

COLOR_TITLE = (1.0, 1.0, 1.0, 1.0)
COLOR_TEXT = (0.85, 0.85, 0.85, 1.0)
COLOR_BUTTON = (1.0, 1.0, 0.2, 1.0)

# Временное событие для выхода в меню
EVENT_CONTINUE = "continue_selected"


class ResultsScene:
    """Экран результатов: исход, причина, статистика, кнопка «В меню»."""

    def __init__(self, state: GameState) -> None:
        self.state = state
        self._prev_input_state: InputState | None = None

    # --- жизненный цикл ---
    def enter(self) -> None:
        self._prev_input_state = None

    def exit(self) -> None:
        pass

    # --- обновление ---
    def update(self, input_state, dt) -> str | None:
        just_pressed = self._just_pressed(input_state)
        self._prev_input_state = input_state

        if Intent.MENU_SELECT in just_pressed:
            return EVENT_CONTINUE
        if Intent.POINTER_CLICK in just_pressed:
            # Проверить, попал ли клик в кнопку «В меню»
            if self._hit_button(input_state.pointer_x, input_state.pointer_y):
                return EVENT_CONTINUE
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

    # --- отрисовка ---
    def render(self, output: IOutputAdapter, dt: float) -> None:
        output.begin_2d()

        # Заголовок: победа или поражение
        if self.state.outcome == GameOutcome.VICTORY:
            title = "Победа!"
        else:
            title = "Поражение"
        output.draw_text(TITLE_X, TITLE_Y, title, TITLE_SIZE, COLOR_TITLE)

        # Строки статистики
        lines = self._build_lines()
        for i, line in enumerate(lines):
            y = LINE_TOP_Y + i * LINE_STEP_Y
            output.draw_text(LINE_X, y, line, LINE_SIZE, COLOR_TEXT)

        # Кнопка «В меню»
        output.draw_text(BUTTON_X, BUTTON_Y, "В меню", BUTTON_SIZE, COLOR_BUTTON)

        output.end_2d()

    def _build_lines(self) -> list[str]:
        """Строки статистики из GameState."""
        s = self.state
        scientists_total = len(s.scientists)
        scientists_delivered = sum(
            1 for x in s.scientists.values()
            if x.state == ScientistState.DELIVERED
        )
        equipment_total = len(s.equipment)
        equipment_delivered = sum(
            1 for x in s.equipment.values()
            if x.state == EquipmentState.DELIVERED
        )
        lines = [
            f"Учёные: {scientists_delivered} / {scientists_total}",
            f"Оборудование: {equipment_delivered} / {equipment_total}",
            f"HP: {s.helicopter.hp:.0f} / {s.config.max_hp:.0f}",
            f"Топливо: {s.helicopter.fuel:.0f} / {s.config.max_fuel:.0f}",
            f"До шторма: {s.storm_remaining:.0f} с",
        ]
        if s.crash_reason:
            lines.append(f"Причина: {s.crash_reason}")
        return lines

    def _hit_button(self, px: float, py: float) -> bool:
        # Кнопка «В меню» на BUTTON_X, BUTTON_Y
        return abs(py - BUTTON_Y) < 0.05 and abs(px - BUTTON_X) < 0.15
