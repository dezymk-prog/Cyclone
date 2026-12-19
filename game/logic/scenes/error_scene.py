from ...contracts.input_state import InputState
from ...output.i_output_adapter import IOutputAdapter


TITLE_X = 0.5
TITLE_Y = 0.30
TITLE_SIZE = 0.06

TEXT_X = 0.5
TEXT_TOP_Y = 0.45
TEXT_STEP_Y = 0.05
TEXT_SIZE = 0.035

COLOR_TITLE = (1.0, 0.4, 0.4, 1.0)
COLOR_TEXT = (0.9, 0.9, 0.9, 1.0)


class ErrorScene:
    """Сцена ошибки загрузки/валидации сценария. 2D-текст через IOutputAdapter.
    Не привязана к вебу (может быть показана через Panda3D)."""

    def __init__(self, message: str) -> None:
        self.message = message
        self._prev_input_state: InputState | None = None

    def enter(self) -> None:
        self._prev_input_state = None

    def exit(self) -> None:
        pass

    def update(self, input_state: InputState, dt: float) -> str | None:
        # Выхода нет — сцена ошибки терминальна.
        self._prev_input_state = input_state
        return None

    def render(self, output: IOutputAdapter, dt: float) -> None:
        output.begin_2d()
        output.draw_text(TITLE_X, TITLE_Y, "Ошибка сценария", TITLE_SIZE,
                         COLOR_TITLE, align="center")
        lines = self._wrap_lines(self.message)
        for i, line in enumerate(lines):
            output.draw_text(
                TEXT_X, TEXT_TOP_Y + i * TEXT_STEP_Y,
                line, TEXT_SIZE, COLOR_TEXT, align="center",
            )
        output.end_2d()
        
    @staticmethod
    def _wrap_lines(message: str, max_len: int = 60) -> list[str]:
        words = message.split()
        lines: list[str] = []
        cur = ""
        for w in words:
            if cur and len(cur) + 1 + len(w) > max_len:
                lines.append(cur)
                cur = w
            else:
                cur = w if not cur else cur + " " + w
        if cur:
            lines.append(cur)
        return lines
