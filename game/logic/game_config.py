from dataclasses import dataclass, field


@dataclass(frozen=True)
class LandingGearConfig:
    # Точки опор в локальных координатах (x, y) — фиксированные
    contact_points: tuple[tuple[float, float], ...] = (
        (0.0, 1.5),
        (-1.0, -1.0),
        (1.0, -1.0),
    )
    max_landing_slope: float = 0.15      # метры разницы высот между опорами
    landing_epsilon: float = 0.15        # допуск касания


@dataclass(frozen=True)
class GameConfig:
    # Вертолёт
    max_hp: float = 100.0
    max_fuel: float = 100.0
    fuel_burn_per_second: float = 2.0
    hp_loss_in_wind_per_second: float = 5.0
    max_slots: int = 15
    landing_speed: float = 1.5  # целевая скорость снижения при LAND, м/с
    landing_speed_tolerance: float = 0.2  # допуск, чтобы не дёргать vz каждый кадр
    safe_landing_vertical_speed: float = 2.5  # порог крушения при LAND
    hard_landing_vertical_speed: float = 4.0  # порог крушения при обычном снижении
    # Шторм
    storm_duration: float = 300.0        # секунд до пика

    landing_gear: LandingGearConfig = field(default_factory=LandingGearConfig)

