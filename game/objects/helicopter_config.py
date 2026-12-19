from dataclasses import dataclass


@dataclass(frozen=True)
class LandingGearConfig:
    contact_points: tuple[tuple[float, float], ...]
    max_landing_slope: float
    landing_epsilon: float
    safe_landing_vertical_speed: float
    hard_landing_vertical_speed: float
    landing_speed: float
    landing_speed_tolerance: float
    landing_descend_factor: float


@dataclass(frozen=True)
class HelicopterConfig:
    max_hp: float
    max_fuel: float
    fuel_burn_per_second: float
    hp_loss_in_wind_per_second: float
    max_slots: int
    accel_forward: float
    accel_strafe: float
    accel_vertical: float
    yaw_speed: float
    landing_gear: LandingGearConfig

    @classmethod
    def ConfigLoad(cls, params: dict) -> "HelicopterConfig":
        gear = LandingGearConfig(
            contact_points=tuple(tuple(p) for p in params["contact_points"]),
            max_landing_slope=params["max_landing_slope"],
            landing_epsilon=params["landing_epsilon"],
            safe_landing_vertical_speed=params["safe_landing_vertical_speed"],
            hard_landing_vertical_speed=params["hard_landing_vertical_speed"],
            landing_speed=params["landing_speed"],
            landing_speed_tolerance=params["landing_speed_tolerance"],
            landing_descend_factor=params["landing_descend_factor"],
        )
        return cls(
            max_hp=params["max_hp"],
            max_fuel=params["max_fuel"],
            fuel_burn_per_second=params["fuel_burn_per_second"],
            hp_loss_in_wind_per_second=params["hp_loss_in_wind_per_second"],
            max_slots=params["max_slots"],
            accel_forward=params["accel_forward"],
            accel_strafe=params["accel_strafe"],
            accel_vertical=params["accel_vertical"],
            yaw_speed=params["yaw_speed"],
            landing_gear=gear,
        )
