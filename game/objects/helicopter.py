from dataclasses import dataclass
from enum import Enum, auto
from typing import Optional

from .helicopter_config import HelicopterConfig


class HelicopterState(Enum):
    FLYING = auto()    # в воздухе, нормальный полёт
    LANDED = auto()    # на земле/площадке (безопасно)
    FALLING = auto()   # падает (необратимая потеря тяги/управления)
    CRASHED = auto()   # разбился


class FailureState(Enum):
    NONE = auto()
    OUT_OF_FUEL = auto()   # необратимо: потеря тяги
    STORM_PEAK = auto()    # необратимо: потеря управления


class WinchState(Enum):
    RETRACTED = auto()
    LOWERING = auto()
    LOWERED = auto()
    ATTACHED = auto()
    RAISING = auto()


@dataclass
class Helicopter:
    config: Optional[HelicopterConfig] = None
    state: HelicopterState = HelicopterState.FLYING
    failure: FailureState = FailureState.NONE
    crash_reason: str = ""
    map_position: tuple[float, float] = (0.0, 0.0)
    rotation: tuple[float, float, float] = (0.0, 0.0, 0.0)
    hp: float = 0.0
    fuel: float = 0.0
    winch_state: WinchState = WinchState.RETRACTED
    winch_length: float = 0.0
    cargo_attached_id: Optional[str] = None
    is_landing_mode: bool = False
    control_disturbed: bool = False
    control_disturbed_remaining: float = 0.0
    ground_contact: Optional[str] = None

    @property
    def is_landed(self) -> bool:
        """Объект сам знает, сел ли он. Не лезем во внутренности."""
        return self.state == HelicopterState.LANDED

    def ConfigSet(self, config: HelicopterConfig) -> None:
        self.config = config

    def StateReset(self) -> None:
        if self.config is not None:
            self.hp = self.config.max_hp
            self.fuel = self.config.max_fuel
        self.state = HelicopterState.FLYING
        self.failure = FailureState.NONE
        self.crash_reason = ""
        self.map_position = (0.0, 0.0)
        self.rotation = (0.0, 0.0, 0.0)
        self.winch_state = WinchState.RETRACTED
        self.winch_length = 0.0
        self.cargo_attached_id = None
        self.is_landing_mode = False
        self.control_disturbed = False
        self.control_disturbed_remaining = 0.0
        self.ground_contact = None