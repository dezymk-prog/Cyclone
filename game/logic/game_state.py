from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional

from .game_config import GameConfig
from ..objects.helicopter import Helicopter
from ..objects.player import Player, RoundState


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
    players: dict[str, Player] = field(default_factory=dict)
    local_id: str = "local"
    scientists: dict[str, Scientist] = field(default_factory=dict)
    equipment: dict[str, Equipment] = field(default_factory=dict)
    storm_remaining: float = 0.0

    def __post_init__(self) -> None:
        # В синглплеере — единственный локальный игрок.
        # Закладка на мультиплеер: игроки добавляются по мере подключения.
        if self.local_id not in self.players:
            self.players[self.local_id] = Player(id=self.local_id)

    def local_helicopter(self) -> Optional[Helicopter]:
        """Вертолёт локального игрока при мультиплеерной игре,
        или единственный при синглплеере."""
        return self.helicopters.get(self.local_id)

    def local_player(self) -> Optional[Player]:
        """Игрок локального устройства (в синглплеере — единственный)."""
        return self.players.get(self.local_id)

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
