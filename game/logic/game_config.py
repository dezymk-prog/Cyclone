from dataclasses import dataclass
import math


class GameConfig:
    """Параметры мира/игры. Всё, что про вертолёт, — в HelicopterConfig.
    Создаётся пустым, заполняется из данных в loading_gameplay."""

    def __init__(self) -> None:
        self.gravity: float = 0.0
        self.drag: float = 0.0
        self.sink_speed: float = 0.0
        self.storm_duration: float = 0.0

    def ConfigLoad(self, data: dict) -> None:
        self.gravity = data["gravity"]
        self.drag = data["drag"]
        self.sink_speed = data["sink_speed"]
        self.storm_duration = data["storm_duration"]


@dataclass(frozen=True)
class CameraConfig:
    alpha: float
    beta: float
    radius: float
    radius_min: float
    radius_max: float

    @classmethod
    def ConfigLoad(cls, data: dict) -> "CameraConfig":
        return cls(
            alpha=data["alpha"],
            beta=data["beta"],
            radius=data["radius"],
            radius_min=data["radius_min"],
            radius_max=data["radius_max"],
        )

    @classmethod
    def ConfigDefault(cls) -> "CameraConfig":
        return cls(
            alpha=-math.pi / 2,
            beta=math.pi / 3,
            radius=40.0,
            radius_min=10.0,
            radius_max=100.0,
        )
