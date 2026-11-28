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
    hard_landing_vertical_speed: float = 4.0   # м/с, выше — крушение
    max_slots: int = 15

    # Шторм
    storm_duration: float = 300.0        # секунд до пика

    landing_gear: LandingGearConfig = field(default_factory=LandingGearConfig)

