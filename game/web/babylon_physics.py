from dataclasses import dataclass, field
import math

from browser import window
from ..contracts.physics_intent import PhysicsIntent
from ..contracts.physics_report import PhysicsReport, ContactInfo, HelicopterWorldContact
from ..contracts.action_frame import VerticalIntent
from ..logic.game_config import GameConfig
from ..objects.helicopter_config import HelicopterConfig


BABYLON = window.BABYLON


@dataclass
class HeliPhysicsState:
    position: list[float] = field(default_factory=lambda: [0.0, 0.0, 6.0])
    velocity: list[float] = field(default_factory=lambda: [0.0, 0.0, 0.0])
    yaw: float = 0.0
    is_touching_ground: bool = False


class BabylonPhysics:
    """Простейшая физика вертолётов. Позиция в 3D: x, y — плоскость, z — высота.
    Состояние — на каждый вертолёт (dict[id, HeliPhysicsState])."""

    def __init__(self, world_map, game_config: GameConfig,
                 start_pos=(0.0, 0.0, 6.0)) -> None:
        self.map = world_map
        self.game_config = game_config
        self._default_start_pos = start_pos
        self._states: dict[str, HeliPhysicsState] = {}

    def _state_get(self, helicopter_id: str) -> HeliPhysicsState:
        st = self._states.get(helicopter_id)
        if st is None:
            st = HeliPhysicsState(position=list(self._default_start_pos))
            self._states[helicopter_id] = st
        return st

    def step(self, helicopter_id: str, heli_config: HelicopterConfig,
             intent: PhysicsIntent, dt: float) -> PhysicsReport:
        st = self._state_get(helicopter_id)
        impact_vz = 0.0

        # Горизонтальное ускорение в мировых осях по yaw
        cy = math.cos(st.yaw)
        sy = math.sin(st.yaw)

        ay = (intent.forward * cy - intent.strafe * sy) * heli_config.accel_forward
        ax = (intent.forward * sy + intent.strafe * cy) * heli_config.accel_strafe

        # Вертикаль
        gear = heli_config.landing_gear
        if intent.vertical == VerticalIntent.ASCEND:
            az = heli_config.accel_vertical
        elif intent.vertical == VerticalIntent.DESCEND:
            az = -heli_config.accel_vertical
        elif intent.vertical == VerticalIntent.LAND:
            az = -heli_config.accel_vertical * gear.landing_descend_factor
        else:
            az = -self.game_config.gravity

        if intent.target_vertical_speed is not None:
            target = intent.target_vertical_speed
            tol = gear.landing_speed_tolerance
            if st.velocity[2] > target + tol:
                st.velocity[2] = max(target, st.velocity[2] - heli_config.accel_vertical * dt)
            elif st.velocity[2] < target - tol:
                st.velocity[2] = min(target, st.velocity[2] + heli_config.accel_vertical * dt)
        else:
            az += self.game_config.gravity
            st.velocity[2] += az * dt

        # Интеграция
        st.velocity[0] += ax * dt
        st.velocity[1] += ay * dt

        # Драг
        for i in range(3):
            st.velocity[i] *= (1.0 - self.game_config.drag * dt)

        st.position[0] += st.velocity[0] * dt
        st.position[1] += st.velocity[1] * dt
        st.position[2] += st.velocity[2] * dt

        # Yaw
        st.yaw += intent.yaw * heli_config.yaw_speed * dt

        events = []
        # Коллизия с землёй
        st.is_touching_ground = False
        ground_z = self._ground_z_under_helicopter(st, heli_config)

        if st.position[2] <= ground_z:
            impact_vz = st.velocity[2]
            st.position[2] = ground_z
            if st.velocity[2] < 0.0:
                st.velocity[2] = 0.0
            st.is_touching_ground = True

        px = st.position[0]
        py = st.position[1]
        water_level = self.map.water_level_at(px, py)
        if water_level is not None and st.position[2] < water_level:
            st.velocity[2] = self.game_config.sink_speed
            bottom = self.map.bottom_height_at(px, py)
            if bottom is not None and st.position[2] < bottom:
                st.position[2] = bottom
                st.velocity[2] = 0.0

        return PhysicsReport(
            position_3d=tuple(st.position),
            velocity_3d=tuple(st.velocity),
            rotation_3d=(st.yaw, 0.0, 0.0),
            is_touching_ground=st.is_touching_ground,
            impact_vertical_speed=impact_vz,
            events=events,
        )

    def _ground_z_under_helicopter(self, st: HeliPhysicsState,
                                   heli_config: HelicopterConfig) -> float:
        x, y, z = st.position
        pad = self.map.landing_pad_at(x, y)
        if pad is not None:
            return pad.height
        if self.map.is_water_at(x, y):
            return float("-inf")
        max_ground = float("-inf")
        cy = math.cos(st.yaw)
        sy = math.sin(st.yaw)
        for lx, ly in heli_config.landing_gear.contact_points:
            wx = x + lx * cy - ly * sy
            wy = y + lx * sy + ly * cy
            h = self.map.height_at(wx, wy)
            max_ground = max(max_ground, h)
        return max_ground

    def reset(self, helicopter_id: str, start_pos=None) -> None:
        st = self._state_get(helicopter_id)
        if start_pos is None:
            start_pos = self._default_start_pos
        st.position = list(start_pos)
        st.velocity = [0.0, 0.0, 0.0]
        st.yaw = 0.0
        st.is_touching_ground = False