import math

from ..contracts.action_frame import ActionFrame, VerticalIntent, WinchIntent
from .game_config import GameConfig
from .game_state import GameState
from ..objects.helicopter import (
    Helicopter, HelicopterState, FailureState, WinchState,
)
from ..objects.helicopter_config import HelicopterConfig
from ..objects.player import RoundState
from ..contracts.physics_intent import PhysicsIntent
from ..contracts.physics_report import (
    PhysicsReport, HelicopterWorldContact, CargoWorldContact,
    HelicopterCargoContact, CargoAttachFailed,
)
from ..map.world_map import WorldMap
from uplog.log_level import LogLevel


class GameLogic:
    def __init__(self, state: GameState, world_map: WorldMap, logger) -> None:
        self.state = state
        self.map = world_map
        self._logger = logger

    # ---------- главный тик ----------
    def tick(self, helicopter_id: str, frame: ActionFrame,
             report: PhysicsReport, dt: float) -> PhysicsIntent:
        player = self.state.local_player()
        if player is not None and player.round_state != RoundState.IN_PROGRESS:
            return PhysicsIntent()  # раунд окончен — ввод игнорируется

        heli = self.state.helicopters.get(helicopter_id)
        if heli is None or heli.config is None:
            self._logger.uplog(
                LogLevel.WARNING,
                f"game_logic: no helicopter/config for id '{helicopter_id}'",
            )
            return PhysicsIntent()

        if heli.state == HelicopterState.CRASHED:
            return PhysicsIntent()  # разбился — ввод игнорируется

        # 1. Обработать факты прошлого кадра
        self._apply_report(
            heli, report, dt,
            is_landing_mode=(frame.vertical == VerticalIntent.LAND),
        )

        # 2. Обновить таймер шторма (мир — один на всех)
        self.state.storm_remaining = max(0.0, self.state.storm_remaining - dt)
        if self.state.storm_remaining <= 0.0 and heli.state != HelicopterState.CRASHED:
            self._fail(heli, FailureState.STORM_PEAK)

        # 3. Обновить топливо (расход в полёте)
        if heli.state != HelicopterState.CRASHED and not heli.is_landed:
            heli.fuel = max(0.0, heli.fuel - heli.config.fuel_burn_per_second * dt)
            if heli.fuel <= 0.0:
                self._fail(heli, FailureState.OUT_OF_FUEL)

        # 4. Обновить временные воздействия (ветер/турбулентность)
        if heli.control_disturbed_remaining > 0.0:
            heli.control_disturbed_remaining = max(
                0.0, heli.control_disturbed_remaining - dt
            )
            if heli.control_disturbed_remaining <= 0.0:
                heli.control_disturbed = False

        # 5. Сформировать намерение
        return self._make_intent(heli, frame)

    # ---------- обработка отчёта физики ----------
    def _apply_report(self, heli: Helicopter, report: PhysicsReport,
                      dt: float, is_landing_mode: bool) -> None:
        x, y, z = report.position_3d
        vx, vy, vz = report.velocity_3d

        heli.map_position = (x, y)
        heli.rotation = report.rotation_3d

        for ev in report.events:
            if isinstance(ev, HelicopterWorldContact):
                self._crash(heli, f"hit_{ev.contact.obstacle_type}")
                return
            if isinstance(ev, CargoWorldContact):
                self._crash(heli, f"cargo_hit_{ev.contact.obstacle_type}")
                return
            if isinstance(ev, HelicopterCargoContact):
                self._crash(heli, "cargo_hit_helicopter")
                return
            if isinstance(ev, CargoAttachFailed):
                heli.winch_state = WinchState.LOWERED
                heli.cargo_attached_id = None

        # Озеро выше уровня моря
        water_level = self.map.water_level_at(x, y)
        if water_level is not None and z < water_level:
            self._crash(heli, "fell_into_water")
            return
        # Посадка / рельеф
        self._check_landing(heli, report, is_landing_mode)

    def _check_landing(self, heli: Helicopter, report, is_landing_mode):
        x, y, z = report.position_3d
        cfg = heli.config
        gear = cfg.landing_gear

        if not report.is_touching_ground:
            if heli.state == HelicopterState.LANDED:
                heli.state = HelicopterState.FLYING
            heli.ground_contact = None
            return

        vz_at_impact = report.impact_vertical_speed

        pad = self.map.landing_pad_at(x, y)
        if pad is not None:
            threshold = (
                gear.safe_landing_vertical_speed
                if is_landing_mode
                else gear.hard_landing_vertical_speed
            )
            if abs(vz_at_impact) > threshold:
                self._crash(heli, "hard_landing_on_pad")
            else:
                heli.state = HelicopterState.LANDED
                heli.ground_contact = pad.id
            return

        slope, heights = self._compute_landing_slope(heli, report)
        if slope > gear.max_landing_slope:
            self._crash(heli, "landed_on_slope")
            return
        threshold = (
            gear.safe_landing_vertical_speed
            if is_landing_mode
            else gear.hard_landing_vertical_speed
        )
        if abs(vz_at_impact) > threshold:
            self._crash(heli, "hard_landing_on_terrain")
            return
        heli.state = HelicopterState.LANDED
        heli.ground_contact = "terrain"

    def _compute_landing_slope(self, heli: Helicopter,
                               report: PhysicsReport) -> tuple[float, list[float]]:
        x, y, _ = report.position_3d
        yaw = report.rotation_3d[0]
        gear = heli.config.landing_gear
        heights = []
        for lx, ly in gear.contact_points:
            wx = x + lx * math.cos(yaw) - ly * math.sin(yaw)
            wy = y + lx * math.sin(yaw) + ly * math.cos(yaw)
            heights.append(self.map.height_at(wx, wy))
        return max(heights) - min(heights), heights

    # ---------- намерение ----------
    def _make_intent(self, heli: Helicopter,
                     frame: ActionFrame) -> PhysicsIntent:
        cfg = heli.config

        if heli.is_landed:
            return PhysicsIntent(
                forward=0.0,
                strafe=0.0,
                yaw=0.0,
                vertical=frame.vertical,
                is_landing_mode=(frame.vertical == VerticalIntent.LAND),
                target_vertical_speed=None,
                winch=frame.winch,
            )

        target_vz = None
        if frame.vertical == VerticalIntent.LAND:
            target_vz = -cfg.landing_gear.landing_speed

        return PhysicsIntent(
            forward=frame.forward,
            strafe=frame.strafe,
            yaw=frame.yaw,
            vertical=frame.vertical,
            is_landing_mode=(frame.vertical == VerticalIntent.LAND),
            target_vertical_speed=target_vz,
            winch=frame.winch,
        )

    # ---------- необратимый отказ (потеря тяги/управления) ----------
    def _fail(self, heli: Helicopter, failure: FailureState) -> None:
        if heli.state in (HelicopterState.FLYING, HelicopterState.LANDED):
            heli.state = HelicopterState.FALLING
        if heli.failure == FailureState.NONE:
            heli.failure = failure

    # ---------- временное воздействие (порыв ветра/турбулентность) ----------
    def _disturb(self, heli: Helicopter, duration: float) -> None:
        """Временное воздействие: вертолёт «переживает» его и возвращается в FLYING.
        Не меняет state на FALLING и не ставит FailureState."""
        heli.control_disturbed = True
        heli.control_disturbed_remaining = max(
            heli.control_disturbed_remaining, duration
        )

    # ---------- крушение ----------
    def _crash(self, heli: Helicopter, reason: str) -> None:
        if heli.state == HelicopterState.CRASHED:
            return
        heli.state = HelicopterState.CRASHED
        heli.crash_reason = reason
        # Закладка на мультиплеер: при крушении вертолёта раунд для игрока
        # не заканчивается сразу — только по окончанию раунда.
        # В синглплеере игрок один — сразу поражение.
        player = self.state.local_player()
        if player is not None:
            player.round_state = RoundState.LOSE