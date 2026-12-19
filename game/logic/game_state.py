from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional

from .game_config import GameConfig, HelicopterConfig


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
    config: Optional[HelicopterConfig] = None
    map_position: tuple[float, float] = (0.0, 0.0)
    rotation: tuple[float, float, float] = (0.0, 0.0, 0.0)
    hp: float = 0.0
    fuel: float = 0.0
    winch_state: WinchState = WinchState.RETRACTED
    winch_length: float = 0.0
    cargo_attached_id: Optional[str] = None
    is_landed: bool = False
    is_landing_mode: bool = False
    control_disturbed: bool = False
    ground_contact: Optional[str] = None

    def ConfigSet(self, config: HelicopterConfig) -> None:
        self.config = config

    def StateReset(self) -> None:
        if self.config is not None:
            self.hp = self.config.max_hp
            self.fuel = self.config.max_fuel
        self.map_position = (0.0, 0.0)
        self.rotation = (0.0, 0.0, 0.0)
        self.winch_state = WinchState.RETRACTED
        self.winch_length = 0.0
        self.cargo_attached_id = None
        self.is_landed = False
        self.is_landing_mode = False
        self.control_disturbed = False
        self.ground_contact = None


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
    helicopters: dict[str, Helicopter] = field(default_factory=dict)
    local_id: str = "local"
    scientists: dict[str, Scientist] = field(default_factory=dict)
    equipment: dict[str, Equipment] = field(default_factory=dict)
    storm_remaining: float = 0.0
    outcome: GameOutcome = GameOutcome.IN_PROGRESS
    crash_reason: str = ""

    def local_helicopter(self) -> Optional[Helicopter]:
        """Вертолёт локального игрока при мультиплеерной игре,
        или единственный при синглплеере."""
        return self.helicopters.get(self.local_id)

    def slots_used(self, helicopter_id: str) -> int:
        used = sum(
            1 for s in self.scientists.values()
            if s.state == ScientistState.ON_BOARD
        )
        used += sum(
            2 for e in self.equipment.values()
            if e.state == EquipmentState.ON_BOARD
        )
        return used

    def slots_free(self, helicopter_id: str) -> int:
        heli = self.helicopters.get(helicopter_id)
        if heli is None:
            return 0
        return heli.config.max_slots - self.slots_used(helicopter_id)