from scenario.transitions import TRANSITION_GAME_FINISHED
from ..game_state import GameState
from ..game_logic import GameLogic
from ...contracts.physics_report import PhysicsReport
from ...contracts.input_state import InputState
from ...contracts.camera_mode import CameraMode
from ...output.i_output_adapter import IOutputAdapter
from ...input.gameplay_input_mapper import GameplayInputMapper
from ...objects.player import RoundState


# --- HUD: пропорции (нормализованные координаты 0..1, y=0 — верх) ---
HP_BAR_X = 0.05
HP_BAR_Y = 0.03
HP_BAR_W = 0.40
HP_BAR_H = 0.02

FUEL_BAR_W = 0.02
FUEL_BAR_H = 0.40
FUEL_BAR_RIGHT_MARGIN = 0.03
FUEL_BAR_Y = 0.10
FUEL_BAR_X = 1.0 - FUEL_BAR_RIGHT_MARGIN - FUEL_BAR_W   # правый край у края с отступом

TEXT_X = 0.05
TEXT_TOP_Y = 0.08
TEXT_STEP_Y = 0.04
TEXT_SIZE = 0.025

COLOR_HP = (0.3, 0.8, 0.3, 1.0)
COLOR_FUEL = (0.3, 0.6, 0.9, 1.0)
COLOR_TEXT = (0.9, 0.9, 0.9, 1.0)
COLOR_BAR_BG = (0.2, 0.2, 0.2, 1.0)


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
        start_pos: tuple[float, float, float] = (0.0, 0.0, 6.0),
        output: IOutputAdapter = None,
    ) -> None:
        self.state = state
        self.logic = logic
        self.physics = physics
        self.camera = camera_controller
        self.mapper = mapper
        self.last_report = start_report
        self.start_pos = start_pos
        self._output = output

    # --- жизненный цикл ---
    def enter(self) -> None:
        cfg = self.state.config
        local_id = self.state.local_id
        heli = self.state.local_helicopter()
        if heli is not None:
            heli.StateReset()
        player = self.state.local_player()
        if player is not None:
            player.round_state = RoundState.IN_PROGRESS
        self.state.storm_remaining = cfg.storm_duration
        self.state.scientists.clear()
        self.state.equipment.clear()
        self.physics.reset(local_id, self.start_pos)
        self.camera.reset()
        self.last_report = PhysicsReport(
            position_3d=self.start_pos,
            velocity_3d=(0.0, 0.0, 0.0),
            rotation_3d=(0.0, 0.0, 0.0),
        )

    def exit(self) -> None:
        pass

    # --- обновление ---
    def update(self, input_state: InputState, dt: float) -> str | None:
        local_id = self.state.local_id
        heli = self.state.local_helicopter()
        frame = self.mapper.map(input_state)
        intent = self.logic.tick(local_id, frame, self.last_report, dt)
        if heli is not None and heli.config is not None:
            self.last_report = self.physics.step(
                local_id, heli.config, intent, dt
            )
        mode = CameraMode.LOOK if frame.look_around else CameraMode.FLIGHT
        self.camera.update(self.last_report, mode)

        player = self.state.local_player()
        if player is not None and player.round_state != RoundState.IN_PROGRESS:
            return TRANSITION_GAME_FINISHED
        return None

    # --- отрисовка ---
    def render(self, output: IOutputAdapter, dt: float) -> None:
        local_id = self.state.local_id
        output.render_gameplay(self.state, {local_id: self.last_report})
        self._render_hud(output)

    def _render_hud(self, output: IOutputAdapter) -> None:
        local_id = self.state.local_id
        heli = self.state.local_helicopter()
        if heli is None or heli.config is None:
            return
        cfg = heli.config

        hp_ratio = max(0.0, min(1.0, heli.hp / cfg.max_hp))
        output.draw_rect(HP_BAR_X, HP_BAR_Y, HP_BAR_W, HP_BAR_H, COLOR_BAR_BG)
        output.draw_rect(HP_BAR_X, HP_BAR_Y, HP_BAR_W * hp_ratio, HP_BAR_H, COLOR_HP)

        fuel_ratio = max(0.0, min(1.0, heli.fuel / cfg.max_fuel))
        output.draw_rect(FUEL_BAR_X, FUEL_BAR_Y, FUEL_BAR_W, FUEL_BAR_H, COLOR_BAR_BG)
        output.draw_rect(FUEL_BAR_X, FUEL_BAR_Y, FUEL_BAR_W, FUEL_BAR_H * fuel_ratio, COLOR_FUEL)

        x, y, z = self.last_report.position_3d
        vz = self.last_report.velocity_3d[2]
        player = self.state.local_player()
        round_name = player.round_state.name if player is not None else "?"
        lines = [
            f"HP: {heli.hp:.0f}/{cfg.max_hp:.0f}",
            f"Fuel: {heli.fuel:.0f}/{cfg.max_fuel:.0f}",
            f"Alt: {z:.1f}  Vz: {vz:.2f}",
            f"Slots: {self.state.slots_free(local_id)}",
            f"Storm: {self.state.storm_remaining:.0f}s",
            f"State: {heli.state.name}",
            f"Round: {round_name}",
        ]
        for i, line in enumerate(lines):
            output.draw_text(
                TEXT_X, TEXT_TOP_Y + i * TEXT_STEP_Y,
                line, TEXT_SIZE, COLOR_TEXT, align="left",
            )
