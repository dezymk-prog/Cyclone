from dataclasses import dataclass
from enum import Enum, auto
from typing import Optional


class RoundState(Enum):
    IN_PROGRESS = auto()
    WIN = auto()
    LOSE = auto()
    DRAW = auto()


@dataclass
class Player:
    """Игрок (закладка на мультиплеер: у каждого игрока свой RoundState)."""
    id: str
    round_state: RoundState = RoundState.IN_PROGRESS
    helicopter_id: Optional[str] = None
