from scenario.transitions import TRANSITION_LOADING_DONE
from ...output.i_output_adapter import IOutputAdapter


TITLE_X = 0.5
TITLE_Y = 0.40
TITLE_SIZE = 0.06

BAR_X = 0.25
BAR_Y = 0.55
BAR_W = 0.50
BAR_H = 0.03

COLOR_TITLE = (1.0, 1.0, 1.0, 1.0)
COLOR_BAR = (0.3, 0.6, 0.9, 1.0)


class LoadingResultsScene:
    """Заглушка загрузки перед результатами: заголовок и фиктивный прогресс-бар."""

    def __init__(self, duration: float = 0.8, title: str = "Обработка...") -> None:
        self.duration = duration
        self.title = title
        self._elapsed = 0.0

    # --- жизненный цикл ---
    def enter(self) -> None:
        self._elapsed = 0.0

    def exit(self) -> None:
        pass

    # --- обновление ---
    def update(self, input_state, dt: float) -> str | None:
        self._elapsed += dt
        if self._elapsed >= self.duration:
            return TRANSITION_LOADING_DONE
        return None

    # --- отрисовка ---
    def render(self, output: IOutputAdapter, dt: float) -> None:
        progress = min(1.0, self._elapsed / self.duration)
        output.begin_2d()
        output.draw_text(TITLE_X, TITLE_Y, self.title, TITLE_SIZE,
                         COLOR_TITLE, align="center")
        output.draw_progress_bar(BAR_X, BAR_Y, BAR_W, BAR_H, progress, COLOR_BAR)
        output.end_2d()
