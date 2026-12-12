from dataclasses import dataclass, field
from typing import Optional, Union


@dataclass(frozen=True)
class ContactInfo:
    obstacle_type: str          # "structure" | "tree" | "other_obstacle"
    impact_point: tuple[float, float, float]
    relative_speed: float


@dataclass(frozen=True)
class HelicopterWorldContact:
    contact: ContactInfo


@dataclass(frozen=True)
class CargoWorldContact:
    cargo_id: str
    contact: ContactInfo


@dataclass(frozen=True)
class HelicopterCargoContact:
    cargo_id: str
    contact: ContactInfo
    is_landing_mode: bool


@dataclass(frozen=True)
class CargoAttachFailed:
    cargo_id: str
    reason: str


PhysicsEvent = Union[
    HelicopterWorldContact,
    CargoWorldContact,
    HelicopterCargoContact,
    CargoAttachFailed,
]


@dataclass(frozen=True)
class PhysicsReport:
    position_3d: tuple[float, float, float]
    velocity_3d: tuple[float, float, float]
    rotation_3d: tuple[float, float, float]   # (yaw, pitch, roll) в радианах
    is_touching_ground: bool = False
    impact_vertical_speed: float = 0.0
    cargo_position_3d: Optional[tuple[float, float, float]] = None
    cargo_attached: bool = False
    events: list[PhysicsEvent] = field(default_factory=list)

