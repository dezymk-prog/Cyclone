from dataclasses import dataclass
from enum import Enum, auto


class VerticalIntent(Enum):
    HOLD = auto()
    ASCEND = auto()
    DESCEND = auto()
    LAND = auto()


class WinchIntent(Enum):
    NONE = auto()
    LOWER = auto()
    RAISE = auto()


@dataclass(frozen=True)
class ActionFrame:
    forward: float = 0.0
    strafe: float = 0.0
    yaw: float = 0.0
    vertical: VerticalIntent = VerticalIntent.HOLD
    winch: WinchIntent = WinchIntent.NONE
    interact: bool = False
    toggle_map: bool = False
    look_around: bool = False
