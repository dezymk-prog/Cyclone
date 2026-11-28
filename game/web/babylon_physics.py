from browser import window
from ..logic.physics_intent import PhysicsIntent
from ..logic.physics_report import PhysicsReport, ContactInfo, HelicopterWorldContact
from ..logic.action_frame import VerticalIntent


BABYLON = window.BABYLON


class BabylonPhysics:
    """Простейшая физика вертолёта. Позиция в 3D: x, y — плоскость, z — высота."""

    def __init__(self, start_pos=(0.0, 0.0, 6.0)) -> None:
        self.position = list(start_pos)   # x, y, z
        self.velocity = [0.0, 0.0, 0.0]   # vx, vy, vz
        self.yaw = 0.0

        self.accel_forward = 6.0
        self.accel_strafe = 6.0
        self.accel_vertical = 15.0
        self.gravity = -9.81
        self.drag = 0.6
        self.yaw_speed = 1.5

    def step(self, intent: PhysicsIntent, dt: float) -> PhysicsReport:
        # Горизонтальное ускорение в мировых осях по yaw
        import math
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

        # Гравитация всегда
        az += self.gravity

        # Интеграция
        self.velocity[0] += ax * dt
        self.velocity[1] += ay * dt
        self.velocity[2] += az * dt

        # Драг
        for i in range(3):
            self.velocity[i] *= (1.0 - self.drag * dt)

        self.position[0] += self.velocity[0] * dt
        self.position[1] += self.velocity[1] * dt
        self.position[2] += self.velocity[2] * dt

        # Yaw
        self.yaw += intent.yaw * self.yaw_speed * dt

        # Заглушка: столкновение с «препятствием» — куб в точке (30, 30), радиус 5
        events = []
        dx = self.position[0] - 30.0
        dy = self.position[1] - 30.0
        if (dx * dx + dy * dy) < 25.0 and self.position[2] < 5.0:
            events.append(HelicopterWorldContact(
                contact=ContactInfo(
                    obstacle_type="structure",
                    impact_point=tuple(self.position),
                    relative_speed=abs(self.velocity[0]) + abs(self.velocity[1]),
                )
            ))

        return PhysicsReport(
            position_3d=tuple(self.position),
            velocity_3d=tuple(self.velocity),
            rotation_3d=(self.yaw, 0.0, 0.0),
            events=events,
        )

