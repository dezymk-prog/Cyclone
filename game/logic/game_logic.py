import math

from .action_frame import ActionFrame, VerticalIntent, WinchIntent
from .game_config import GameConfig
from .game_state import (
    GameState, GameOutcome, Helicopter, WinchState,
)
from .physics_intent import PhysicsIntent
from .physics_report import (
    PhysicsReport, HelicopterWorldContact, CargoWorldContact,
    HelicopterCargoContact, CargoAttachFailed,
)
from ..map.world_map import WorldMap


class GameLogic:
    def __init__(self, state: GameState, world_map: WorldMap) -> None:
        self.state = state
        self.map = world_map

    # ---------- главный тик ----------
    def tick(self, frame: ActionFrame, report: PhysicsReport, dt: float) -> PhysicsIntent:
        if self.state.outcome != GameOutcome.IN_PROGRESS:
            return PhysicsIntent()  # ввод игнорируется

        # 1. Обработать факты прошлого кадра
        self._apply_report(report, dt)

        # 2. Обновить таймер шторма
        self.state.storm_remaining = max(0.0, self.state.storm_remaining - dt)
        if self.state.storm_remaining <= 0.0 and self.state.outcome == GameOutcome.IN_PROGRESS:
            self._crash("storm_peak")

        # 3. Обновить топливо (расход в полёте)
        heli = self.state.helicopter
        if not heli.is_landed:
            heli.fuel = max(0.0, heli.fuel - self.state.config.fuel_burn_per_second * dt)
            if heli.fuel <= 0.0:
                self._crash("out_of_fuel")

        # 4. Сформировать намерение
        return self._make_intent(frame)

    # ---------- обработка отчёта физики ----------
    def _apply_report(self, report: PhysicsReport, dt: float) -> None:
        heli = self.state.helicopter
        x, y, z = report.position_3d
        vx, vy, vz = report.velocity_3d

        # Обновить 2D-позицию (проекция)
        heli.map_position = (x, y)
        heli.rotation = report.rotation_3d

        # События: препятствия и груз
        for ev in report.events:
            if isinstance(ev, HelicopterWorldContact):
                self._crash(f"hit_{ev.contact.obstacle_type}")
                return
            if isinstance(ev, CargoWorldContact):
                self._crash(f"cargo_hit_{ev.contact.obstacle_type}")
                return
            if isinstance(ev, HelicopterCargoContact):
                self._crash("cargo_hit_helicopter")
                return
            if isinstance(ev, CargoAttachFailed):
                heli.winch_state = WinchState.LOWERED
                heli.cargo_attached_id = None

        # Море
        if z < 0.0:
            self._crash("fell_into_sea")
            return

        # Посадка / рельеф
        self._check_landing(report)

    def _check_landing(self, report: PhysicsReport) -> None:
        heli = self.state.helicopter
        x, y, z = report.position_3d
        _, _, vz = report.velocity_3d
        cfg = self.state.config

        # Площадка (горизонтальная по определению)
        pad = self.map.landing_pad_at(x, y)
        if pad is not None:
            if abs(z - pad.height) < cfg.landing_gear.landing_epsilon:
                if abs(vz) > cfg.hard_landing_vertical_speed:
                    self._crash("hard_landing_on_pad")
                else:
                    heli.is_landed = True
                    heli.ground_contact = pad.id
            else:
                heli.is_landed = False
                heli.ground_contact = None
            return

        # Рельеф: наклон по точкам опор
        slope, heights = self._compute_landing_slope(report)
        min_h = min(heights)

        if abs(z - min_h) < cfg.landing_gear.landing_epsilon:
            if slope > cfg.landing_gear.max_landing_slope:
                self._crash("landed_on_slope")
                return
            if abs(vz) > cfg.hard_landing_vertical_speed:
                self._crash("hard_landing_on_terrain")
                return
            heli.is_landed = True
            heli.ground_contact = "terrain"
        else:
            heli.is_landed = False
            heli.ground_contact = None

    def _compute_landing_slope(self, report: PhysicsReport) -> tuple[float, list[float]]:
        x, y, _ = report.position_3d
        yaw = report.rotation_3d[0]
        gear = self.state.config.landing_gear
        heights = []
        for lx, ly in gear.contact_points:
            wx = x + lx * math.cos(yaw) - ly * math.sin(yaw)
            wy = y + lx * math.sin(yaw) + ly * math.cos(yaw)
            heights.append(self.map.height_at(wx, wy))
        return max(heights) - min(heights), heights

    # ---------- намерение ----------
    def _make_intent(self, frame: ActionFrame) -> PhysicsIntent:
        heli = self.state.helicopter
        return PhysicsIntent(
            forward=frame.forward,
            strafe=frame.strafe,
            yaw=frame.yaw,
            vertical=frame.vertical,
            is_landing_mode=(frame.vertical == VerticalIntent.LAND),
            winch=frame.winch,
            cargo_attach_request=None,
            cargo_detach_request=False,
        )

    # ---------- крушение ----------
    def _crash(self, reason: str) -> None:
        if self.state.outcome == GameOutcome.IN_PROGRESS:
            self.state.outcome = GameOutcome.CRASHED
            self.state.crash_reason = reason

