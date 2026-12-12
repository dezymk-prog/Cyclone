from browser import window
from ..contracts.physics_intent import PhysicsIntent
from ..contracts.physics_report import PhysicsReport, ContactInfo, HelicopterWorldContact
from ..contracts.action_frame import VerticalIntent
import math


BABYLON = window.BABYLON


class BabylonPhysics:
    """Простейшая физика вертолёта. Позиция в 3D: x, y — плоскость, z — высота."""

    def __init__(self,  world_map, landing_gear, start_pos=(0.0, 0.0, 6.0)) -> None:
        self.map = world_map
        self.gear = landing_gear
        self.is_touching_ground = False

        self.position = list(start_pos)   # x, y, z
        self.velocity = [0.0, 0.0, 0.0]   # vx, vy, vz
        self.yaw = 0.0

        self.accel_forward = 6.0
        self.accel_strafe = 6.0
        self.accel_vertical = 15.0
        self.gravity = -9.81
        self.drag = 0.6
        self.yaw_speed = 1.5
        self.sink_speed = -1.0  # скорость погружения под водой, м/с

    def step(self, intent: PhysicsIntent, dt: float) -> PhysicsReport:
        impact_vz = 0.0

        # Горизонтальное ускорение в мировых осях по yaw
        cy = math.cos(self.yaw)
        sy = math.sin(self.yaw)

        ay = (intent.forward * cy - intent.strafe * sy) * self.accel_forward
        ax = (intent.forward * sy + intent.strafe * cy) * self.accel_strafe

        # Вертикаль
        if intent.vertical == VerticalIntent.ASCEND:
            az = self.accel_vertical
        elif intent.vertical == VerticalIntent.DESCEND:
            az = -self.accel_vertical
        elif intent.vertical == VerticalIntent.LAND:
            az = -self.accel_vertical * 0.5
        else:
            az = -self.gravity

        if intent.target_vertical_speed is not None:
            # Автопилот посадки: подводим vz к целевой, не давая уйти ниже
            target = intent.target_vertical_speed
            tol = 0.0  # можно взять из конфига, но физика не знает GameConfig — передайте в конструктор
            if self.velocity[2] > target + tol:
                # снижаемся быстрее цели — тормозим
                self.velocity[2] = max(target, self.velocity[2] - self.accel_vertical * dt)
            elif self.velocity[2] < target - tol:
                # снижаемся медленнее цели (или набираем) — подводим к цели
                self.velocity[2] = min(target, self.velocity[2] + self.accel_vertical * dt)
            # Внешние силы (ветер) — сюда, после автопилота
            # self.velocity[2] += wind_force_z * dt
            # иначе — в пределах допуска, не трогаем
        else:
            # Гравитация, при отключенном автопилоте
            az += self.gravity
            # обычная интеграция (ASCEND, DESCEND, HOLD)
            self.velocity[2] += az * dt

        # Интеграция
        self.velocity[0] += ax * dt
        self.velocity[1] += ay * dt

        # Драг
        for i in range(3):
            self.velocity[i] *= (1.0 - self.drag * dt)

        self.position[0] += self.velocity[0] * dt
        self.position[1] += self.velocity[1] * dt
        self.position[2] += self.velocity[2] * dt

        # Yaw
        self.yaw += intent.yaw * self.yaw_speed * dt

        events = []
        # Коллизия с землёй: проверяем точки опор
        self.is_touching_ground = False
        ground_z = self._ground_z_under_helicopter()

        if self.position[2] <= ground_z:
            # Вертолёт коснулся земли (или ниже)
            impact_vz = self.velocity[2]
            self.position[2] = ground_z
            if self.velocity[2] < 0.0:
                self.velocity[2] = 0.0
            self.is_touching_ground = True

        # после интеграции position[2]:
        px = self.position[0]
        py = self.position[1]
        water_level = self.map.water_level_at(px, py)
        if water_level is not None and self.position[2] < water_level:
            self.velocity[2] = self.sink_speed
            bottom = self.map.bottom_height_at(px, py)
            if bottom is not None and self.position[2] < bottom:
                self.position[2] = bottom
                self.velocity[2] = 0.0

        return PhysicsReport(
            position_3d=tuple(self.position),
            velocity_3d=tuple(self.velocity),
            rotation_3d=(self.yaw, 0.0, 0.0),
            is_touching_ground=self.is_touching_ground,
            impact_vertical_speed=impact_vz,
            events=events,
        )

    def _ground_z_under_helicopter(self) -> float:
        x, y, z = self.position
        # Если над площадкой — высота площадки
        pad = self.map.landing_pad_at(x, y)
        if pad is not None:
            return pad.height
        # Если над водой - -inf
        if self.map.is_water_at(x, y):
            return float("-inf")  # над водой земли нет
        max_ground = float("-inf")
        # Иначе — максимальная высота земли под точками опор
        # (чтобы вертолёт не провалился ни одной опорой)
        cy = math.cos(self.yaw)
        sy = math.sin(self.yaw)
        for lx, ly in self.gear.contact_points:
            wx = x + lx * cy - ly * sy
            wy = y + lx * sy + ly * cy
            h = self.map.height_at(wx, wy)
            max_ground = max(max_ground, h)
        return max_ground

    def reset(self, start_pos=(0.0, 0.0, 6.0)):
        self.position = list(start_pos)
        self.velocity = [0.0, 0.0, 0.0]
        self.yaw = 0.0
        self.is_touching_ground = False