from enum import Enum, auto


class CameraMode(Enum):
    FLIGHT = auto()   # за вертолётом, чуть сверху
    LOOK = auto()     # обзор: игрок вращает вокруг вертолёта
    WINCH = auto()    # (не реализовано) камера следует за крюком лебёдки
