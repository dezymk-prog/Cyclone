from loaders.asset_status import AssetStatus
from scenario.transitions import (
    TRANSITION_LOADING_DONE,
    TRANSITION_LOADING_FAILED,
)
from uplog.log_level import LogLevel
from ...output.i_output_adapter import IOutputAdapter
from ...logic.game_state import GameState
from ...logic.game_config import GameConfig, CameraConfig
from ...objects.helicopter import Helicopter
from ...objects.helicopter_config import HelicopterConfig

TITLE_X = 0.5
TITLE_Y = 0.40
TITLE_SIZE = 0.06

BAR_X = 0.25
BAR_Y = 0.55
BAR_W = 0.50
BAR_H = 0.03

COLOR_TITLE = (1.0, 1.0, 1.0, 1.0)
COLOR_BAR = (0.3, 0.8, 0.3, 1.0)

GROUP_NAME = "loading_gameplay"


class LoadingGameplayScene:
    """Загрузка ресурсов для gameplay: модели/параметры вертолётов и мир."""

    def __init__(
        self,
        asset_manager,
        loaders: dict,
        helicopters: list[dict],
        world_path: str,
        state: GameState,
        output: IOutputAdapter,
        camera,
        logger,
        duration: float = 1.5,
        title: str = "Загрузка...",
    ) -> None:
        self.asset_manager = asset_manager
        self.loaders = loaders
        self.helicopters = helicopters
        self.world_path = world_path
        self.state = state
        self.output = output
        self.camera = camera
        self._logger = logger
        self.duration = duration
        self.title = title
        self._elapsed = 0.0

    # --- жизненный цикл ---
    def enter(self) -> None:
        self._elapsed = 0.0
        self.asset_manager.load(GROUP_NAME, self.loaders)
        self.asset_manager.start()

    def exit(self) -> None:
        pass

    # --- обновление ---
    def update(self, input_state, dt: float) -> str | None:
        self._elapsed += dt
        self.asset_manager.update(dt)
        st = self.asset_manager.status()

        if st == AssetStatus.FAILED:
            return TRANSITION_LOADING_FAILED

        if st == AssetStatus.DONE and self._elapsed >= self.duration:
            self._apply_loaded()
            return TRANSITION_LOADING_DONE

        return None

    def _apply_loaded(self) -> None:
        # Мир: GameConfig + CameraConfig
        world = self.asset_manager.get(GROUP_NAME, self.world_path)
        if world is None:
            self._logger.uplog(
                LogLevel.WARNING,
                f"loading_gameplay: world not loaded: {self.world_path}",
            )
        else:
            self.state.config.ConfigLoad(world)
            if "camera" in world:
                camera_config = CameraConfig.ConfigLoad(world["camera"])
                self.camera.CameraConfigSet(camera_config)
            else:
                self._logger.uplog(
                    LogLevel.WARNING,
                    f"loading_gameplay: no 'camera' section in {self.world_path}",
                )

        # Вертолёты: конфиг + состояние + меш
        for h in self.helicopters:
            hid = h["id"]
            params = self.asset_manager.get(GROUP_NAME, h["params"])
            if params is None:
                self._logger.uplog(
                    LogLevel.WARNING,
                    f"loading_gameplay: params not loaded for '{hid}': {h['params']}",
                )
            else:
                cfg = HelicopterConfig.ConfigLoad(params)
                heli = Helicopter()
                heli.ConfigSet(cfg)
                heli.StateReset()
                self.state.helicopters[hid] = heli

            mesh = self.asset_manager.get(GROUP_NAME, h["model"])
            if mesh is None:
                self._logger.uplog(
                    LogLevel.WARNING,
                    f"loading_gameplay: model not loaded for '{hid}': {h['model']}",
                )
            else:
                self.output.set_helicopter_mesh(hid, mesh)

    # --- отрисовка ---
    def render(self, output: IOutputAdapter, dt: float) -> None:
        real = self.asset_manager.progress()
        fake = min(1.0, self._elapsed / self.duration) if self.duration > 0 else 1.0
        progress = min(real, fake)

        output.begin_2d()
        output.draw_text(TITLE_X, TITLE_Y, self.title, TITLE_SIZE,
                         COLOR_TITLE, align="center")
        output.draw_progress_bar(BAR_X, BAR_Y, BAR_W, BAR_H, progress, COLOR_BAR)
        output.end_2d()
