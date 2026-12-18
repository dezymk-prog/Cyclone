from config import world


class GameConfig:
    """Параметры игры. Заполняется в main_web.py (params + world)."""

    def __init__(self, params: dict) -> None:
        # Мир (константы)
        self.gravity = world.GRAVITY
        self.drag = world.DRAG
        self.sink_speed = world.SINK_SPEED
        self.storm_duration = world.STORM_DURATION

        # Вертолёт (из params.json)
        self.max_hp = params["max_hp"]
        self.max_fuel = params["max_fuel"]
        self.fuel_burn_per_second = params["fuel_burn_per_second"]
        self.hp_loss_in_wind_per_second = params["hp_loss_in_wind_per_second"]
        self.max_slots = params["max_slots"]
        self.accel_forward = params["accel_forward"]
        self.accel_strafe = params["accel_strafe"]
        self.accel_vertical = params["accel_vertical"]
        self.yaw_speed = params["yaw_speed"]
        self.landing_speed = params["landing_speed"]
        self.landing_speed_tolerance = params["landing_speed_tolerance"]
        self.safe_landing_vertical_speed = params["safe_landing_vertical_speed"]
        self.hard_landing_vertical_speed = params["hard_landing_vertical_speed"]
        self.contact_points = tuple(tuple(p) for p in params["contact_points"])
        self.max_landing_slope = params["max_landing_slope"]
        self.landing_epsilon = params["landing_epsilon"]