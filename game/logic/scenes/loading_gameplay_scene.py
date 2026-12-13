from loaders.asset_status import AssetStatus
from ...output.i_output_adapter import IOutputAdapter


# --- Пропорции (нормализованные координаты 0..1, y=0 — верх) ---
TITLE_X = 0.5
TITLE_Y = 0.40
TITLE_SIZE = 0.06

BAR_X = 0.25
BAR_Y = 0.55
BAR_W = 0.50
BAR_H = 0.03

COLOR_TITLE = (1.0, 1.0, 1.0, 1.0)
COLOR_BAR = (0.3, 0.8, 0.3, 1.0)

EVENT_LOADING_DONE = "loading_done"
EVENT_LOADING_FAILED = "loading_failed"

GROUP_NAME = "loading_gameplay"


class LoadingGameplayScene:
    """Загрузка ресурсов для gameplay через AssetManager."""

    def __init__(
        self,
        asset_manager,
        assets: dict[str, object],
        duration: float = 1.5,
        title: str = "Загрузка...",
    ) -> None:
        self.asset_manager = asset_manager
        self.assets = assets   # dict[path, IAssetLoader] (созданы в _build_scenes)
        self.duration = duration
        self.title = title
        self._elapsed = 0.0

    # --- жизненный цикл ---
    def enter(self) -> None:
        self._elapsed = 0.0
        self.asset_manager.load(GROUP_NAME, self.assets)
        self.asset_manager.start()

    def exit(self) -> None:
        # ресурсы освобождает GameSceneManager через flush(GROUP_NAME)
        pass

    # --- обновление ---
    def update(self, input_state, dt: float) -> str | None:
        self._elapsed += dt
        self.asset_manager.update(dt)
        st = self.asset_manager.status()

        if st == AssetStatus.FAILED:
            return EVENT_LOADING_FAILED

        if st == AssetStatus.DONE and self._elapsed >= self.duration:
            return EVENT_LOADING_DONE

        return None

    # --- отрисовка ---
    def render(self, output: IOutputAdapter, dt: float) -> None:
        real = self.asset_manager.progress()
        fake = min(1.0, self._elapsed / self.duration) if self.duration > 0 else 1.0
        progress = min(real, fake)

        output.begin_2d()
        output.draw_text(TITLE_X, TITLE_Y, self.title, TITLE_SIZE, COLOR_TITLE)
        output.draw_progress_bar(BAR_X, BAR_Y, BAR_W, BAR_H, progress, COLOR_BAR)
        output.end_2d()