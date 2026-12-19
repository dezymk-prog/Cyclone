from ..game_state import GameState, ScientistState, EquipmentState
from ...contracts.input_state import InputState
from ...contracts.intent import Intent
from ...output.i_output_adapter import IOutputAdapter
from ...objects.player import RoundState
from scenario.transitions import TRANSITION_CONTINUE_SELECTED


# --- Пропорции (нормализованные координаты 0..1, y=0 — верх) ---
TITLE_X = 0.5
TITLE_Y = 0.10
TITLE_SIZE = 0.08

LINE_X = 0.5
LINE_TOP_Y = 0.30
LINE_STEP_Y = 0.07
LINE_SIZE = 0.04

ITEMS_X = 0.5
ITEMS_TOP_Y = 0.80
ITEMS_STEP_Y = 0.08
ITEMS_SIZE = 0.05
HIT_HALF_W = 0.20

COLOR_TITLE = (1.0, 1.0, 1.0, 1.0)
COLOR_TEXT = (0.85, 0.85, 0.85, 1.0)
COLOR_SELECTED = (1.0, 1.0, 0.2, 1.0)
COLOR_NORMAL = (0.7, 0.7, 0.7, 1.0)


class ResultsScene:
    """Экран результатов: исход, статистика, пункты меню из сценария."""

    def __init__(self, state: GameState, items: list[dict]) -> None:
        self.state = state
        self.items = items          # [{"label": ..., "event": ...}, ...]
        self.selected = 0
        self._prev_input_state: InputState | None = None

    # --- жизненный цикл ---
    def enter(self) -> None:
        self.selected = 0
        self._prev_input_state = None

    def exit(self) -> None:
        pass

    # --- обновление ---
    def update(self, input_state: InputState, dt: float) -> str | None:
        just_pressed = self._just_pressed(input_state)
        self._prev_input_state = input_state

        if not self.items:
            return None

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

    def _hit_test(self, px: float, py: float) -> int | None:
        if px < 0.0 or py < 0.0:
            return None
        for i in range(len(self.items)):
            y = ITEMS_TOP_Y + i * ITEMS_STEP_Y
            if abs(py - y) < ITEMS_STEP_Y / 2 and abs(px - ITEMS_X) < HIT_HALF_W:
                return i
        return None

    # --- отрисовка ---
    def render(self, output: IOutputAdapter, dt: float) -> None:
        output.begin_2d()

        player = self.state.local_player()
        if player is not None and player.round_state == RoundState.WIN:
            title = "Победа!"
        elif player is not None and player.round_state == RoundState.DRAW:
            title = "Ничья"
        else:
            title = "Поражение"
        output.draw_text(TITLE_X, TITLE_Y, title, TITLE_SIZE,
                         COLOR_TITLE, align="center")

        lines = self._build_lines()
        for i, line in enumerate(lines):
            y = LINE_TOP_Y + i * LINE_STEP_Y
            output.draw_text(LINE_X, y, line, LINE_SIZE,
                             COLOR_TEXT, align="center")

        for i, item in enumerate(self.items):
            y = ITEMS_TOP_Y + i * ITEMS_STEP_Y
            color = COLOR_SELECTED if i == self.selected else COLOR_NORMAL
            output.draw_text(ITEMS_X, y, item["label"], ITEMS_SIZE,
                             color, align="center")

        output.end_2d()

    def _build_lines(self) -> list[str]:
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
        heli = s.local_helicopter()
        lines = [
            f"Учёные: {scientists_delivered} / {scientists_total}",
            f"Оборудование: {equipment_delivered} / {equipment_total}",
        ]
        if heli is not None and heli.config is not None:
            lines.append(f"HP: {heli.hp:.0f} / {heli.config.max_hp:.0f}")
            lines.append(f"Топливо: {heli.fuel:.0f} / {heli.config.max_fuel:.0f}")
            if heli.crash_reason:
                lines.append(f"Причина: {heli.crash_reason}")
        lines.append(f"До шторма: {s.storm_remaining:.0f} с")
        return lines
