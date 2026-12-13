from loaders.asset_status import AssetStatus
from ..game_state import GameState, GameOutcome, Helicopter
from ..game_logic import GameLogic
from ...contracts.physics_report import PhysicsReport
from ...contracts.input_state import InputState
from ...contracts.intent import Intent
from ...output.i_output_adapter import IOutputAdapter
from ...input.gameplay_input_mapper import GameplayInputMapper


EVENT_GAME_FINISHED = "game_finished"

# --- HUD: пропорции (нормализованные координаты 0..1, y=0 — верх) ---
HP_BAR_X = 0.05
HP_BAR_Y = 0.03
HP_BAR_W = 0.40
HP_BAR_H = 0.02

FUEL_BAR_X = 0.95
FUEL_BAR_Y = 0.10
FUEL_BAR_W = 0.02
FUEL_BAR_H = 0.40

TEXT_X = 0.05
TEXT_TOP_Y = 0.08
TEXT_STEP_Y = 0.04
TEXT_SIZE = 0.025

COLOR_HP = (0.3, 0.8, 0.3, 1.0)
COLOR_FUEL = (0.3, 0.6, 0.9, 1.0)
COLOR_TEXT = (0.9, 0.9, 0.9, 1.0)

GROUP_NAME = "loading_gameplay"
HELICOPTER_PATH = "assets/models/helicopter/base_model.glb"


class GameplayScene:
    """Геймплей: вертолёт, физика, логика, HUD."""

    def __init__(
        self,
        state: GameState,
        logic: GameLogic,
        physics,
        camera_controller,
        mapper: GameplayInputMapper,
        start_report: PhysicsReport,
        asset_manager,
        output: IOutputAdapter,
    ) -> None:
        self.state = state
        self.logic = logic
        self.physics = physics
        self.camera = camera_controller
        self.mapper = mapper
        self.last_report = start_report
        self.asset_manager = asset_manager
        self._output = output

    # --- жизненный цикл ---
    def enter(self) -> None:
        cfg = self.state.config
        self.state.helicopter = Helicopter(hp=cfg.max_hp, fuel=cfg.max_fuel)
        self.state.outcome = GameOutcome.IN_PROGRESS
        self.state.crash_reason = ""
        self.state.storm_remaining = cfg.storm_duration
        self.physics.reset()
        self.last_report = PhysicsReport(
            position_3d=(0.0, 0.0, 6.0),
            velocity_3d=(0.0, 0.0, 0.0),
            rotation_3d=(0.0, 0.0, 0.0),
        )

        # взять загруженную модель вертолёта и передать в вывод
        mesh = self.asset_manager.get(GROUP_NAME, HELICOPTER_PATH)
        if mesh is not None and hasattr(self._output, "set_helicopter_mesh"):
            self._output.set_helicopter_mesh(mesh)

    def exit(self) -> None:
        pass

    # --- обновление ---
    def update(self, input_state: InputState, dt: float) -> str | None:
        frame = self.mapper.map(input_state)
        intent = self.logic.tick(frame, self.last_report, dt)
        self.last_report = self.physics.step(intent, dt)
        self.camera.update(self.last_report, frame.look_around)

        if self.logic.state.outcome != GameOutcome.IN_PROGRESS:
            return EVENT_GAME_FINISHED
        return None

    # --- отрисовка ---
    def render(self, output: IOutputAdapter, dt: float) -> None:
        output.render_gameplay(self.state, self.last_report)
        self._render_hud(output)

    def _render_hud(self, output: IOutputAdapter) -> None:
        h = self.state.helicopter
        cfg = self.state.config

        hp_ratio = max(0.0, min(1.0, h.hp / cfg.max_hp))
        output.draw_rect(HP_BAR_X, HP_BAR_Y, HP_BAR_W, HP_BAR_H, (0.2, 0.2, 0.2, 1.0))
        output.draw_rect(HP_BAR_X, HP_BAR_Y, HP_BAR_W * hp_ratio, HP_BAR_H, COLOR_HP)

        fuel_ratio = max(0.0, min(1.0, h.fuel / cfg.max_fuel))
        output.draw_rect(FUEL_BAR_X, FUEL_BAR_Y, FUEL_BAR_W, FUEL_BAR_H, (0.2, 0.2, 0.2, 1.0))
        output.draw_rect(FUEL_BAR_X, FUEL_BAR_Y, FUEL_BAR_W, FUEL_BAR_H * fuel_ratio, COLOR_FUEL)

        x, y, z = self.last_report.position_3d
        vz = self.last_report.velocity_3d[2]
        lines = [
            f"HP: {h.hp:.0f}/{cfg.max_hp:.0f}",
            f"Fuel: {h.fuel:.0f}/{cfg.max_fuel:.0f}",
            f"Alt: {z:.1f}  Vz: {vz:.2f}",
            f"Slots: {self.state.slots_free()}",
            f"Storm: {self.state.storm_remaining:.0f}s",
            f"Outcome: {self.state.outcome.name}",
        ]
        for i, line in enumerate(lines):
            output.draw_text(
                TEXT_X, TEXT_TOP_Y + i * TEXT_STEP_Y,
                line, TEXT_SIZE, COLOR_TEXT,
            )