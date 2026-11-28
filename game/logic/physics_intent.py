from dataclasses import dataclass
from typing import Optional

from .action_frame import VerticalIntent, WinchIntent


@dataclass(frozen=True)
class PhysicsIntent:
    forward: float = 0.0
    strafe: float = 0.0
    yaw: float = 0.0
    vertical: VerticalIntent = VerticalIntent.HOLD
    is_landing_mode: bool = False
    target_vertical_speed: Optional[float] = None
    winch: WinchIntent = WinchIntent.NONE
    winch_target_length: Optional[float] = None
    cargo_attach_request: Optional[str] = None
    cargo_detach_request: bool = False

