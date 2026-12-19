from typing import Protocol

from ..logic.game_state import GameState
from ..contracts.physics_report import PhysicsReport


class IOutputAdapter(Protocol):
    """Интерфейс вывода. Сцена рисует 2D-контент в нормализованных координатах (0..1),
    адаптер решает, как его отобразить (2D-плоскость поверх 3D, HTML-оверлей и т.п.)."""

    # --- 3D-сцена (геймплей) ---
    def render_gameplay(self, state: GameState,
                        reports: dict[str, PhysicsReport]) -> None:
        """reports — по всем вертолётам (id → PhysicsReport).
        Сейчас один (local_id); закладка на мультиплеер: сервер пришлёт
        отчёты всех вертолётов. Отвечает за 3D и очистку 2D-слоя;
        HUD рисуется сценой через draw_* поверх (без begin_2d)."""
        ...

    # --- 2D-слой (меню, загрузка, результаты, ошибка) ---
    def begin_2d(self) -> None:
        """Начать 2D-изображение: скрыть 3D и очистить 2D-слой.
        Для 2D-сцен (меню/загрузка/результаты/ошибка)."""
        ...

    def end_2d(self) -> None:
        """Закончить 2D-изображение."""
        ...

    def draw_text(
        self, x: float, y: float, text: str,
        size: float, color: tuple[float, float, float, float],
        align: str = "left",
    ) -> None:
        """Текст в нормализованных координатах (0..1): x — слева направо,
        y — сверху вниз. align: 'left' | 'center' | 'right'."""
        ...

    def draw_rect(
        self, x: float, y: float, w: float, h: float,
        color: tuple[float, float, float, float],
    ) -> None:
        """Прямоугольник в нормализованных координатах (0..1)."""
        ...

    def draw_progress_bar(
        self, x: float, y: float, w: float, h: float,
        value: float, color: tuple[float, float, float, float],
    ) -> None:
        """Полоска прогресса: value от 0.0 до 1.0, заполняется слева направо."""
        ...

    def set_helicopter_mesh(self, helicopter_id: str, mesh) -> None:
        """Положить/заменить меш вертолёта по id.
        Закладка на мультиплеер: сцена загрузки вызовет для каждого
        вертолёта (локального и других игроков)."""
        ...