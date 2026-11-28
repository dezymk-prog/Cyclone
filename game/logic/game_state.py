from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional

from .game_config import GameConfig


class GameOutcome(Enum):
    IN_PROGRESS = auto()
    VICTORY = auto()
    CRASHED = auto()
    OUT_OF_FUEL = auto()
    STORM_PEAK_REACHED = auto()


class ScientistState(Enum):
    WAITING = auto()
    BOARDING = auto()
    ON_BOARD = auto()
    DELIVERED = auto()


class EquipmentState(Enum):
    WAITING = auto()
    ON_HOOK = auto()
    ON_BOARD = auto()
    DELIVERED = auto()


class WinchState(Enum):
    RETRACTED = auto()
    LOWERING = auto()
    LOWERED = auto()
    ATTACHED = auto()
    RAISING = auto()


@dataclass
class Helicopter:
    map_position: tuple[float, float] = (0.0, 0.0)
    rotation: tuple[float, float, float] = (0.0, 0.0, 0.0)
    hp: float = 100.0
    fuel: float = 100.0
    winch_state: WinchState = WinchState.RETRACTED
    winch_length: float = 0.0
    cargo_attached_id: Optional[str] = None
    is_landed: bool = False
    is_landing_mode: bool = False
    control_disturbed: bool = False
    ground_contact: Optional[str] = None


@dataclass
class Scientist:
    id: str
    map_position: tuple[float, float]
    state: ScientistState = ScientistState.WAITING
    boarding_remaining: float = 0.0
    island_id: str = ""


@dataclass
class Equipment:
    id: str
    map_position: tuple[float, float]
    state: EquipmentState = EquipmentState.WAITING
    island_id: str = ""


@dataclass
class GameState:
    config: GameConfig
    helicopter: Helicopter
    scientists: dict[str, Scientist] = field(default_factory=dict)
    equipment: dict[str, Equipment] = field(default_factory=dict)
    storm_remaining: float = 0.0
    outcome: GameOutcome = GameOutcome.IN_PROGRESS
    crash_reason: str = ""

    def slots_used(self) -> int:
        used = sum(
            1 for s in self.scientists.values()
            if s.state == ScientistState.ON_BOARD
        )
        used += sum(
            2 for e in self.equipment.values()
            if e.state == EquipmentState.ON_BOARD
        )
        return used

    def slots_free(self) -> int:
        return self.config.max_slots - self.slots_used()

