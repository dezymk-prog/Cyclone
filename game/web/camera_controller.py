# game/web/camera_controller.py — веб-адаптер камеры
from enum import Enum, auto
from browser import window
import math

from ..logic.game_config import CameraConfig

BABYLON = window.BABYLON


class CameraMode(Enum):
    FLIGHT = auto()   # за вертолётом, чуть сверху
    LOOK = auto()     # обзор: игрок вращает вокруг вертолёта
    WINCH = auto()    # (не реализовано) камера следует за крюком лебёдки


class WebCameraController:
    """Камера с режимами: полёт, обзор (вокруг вертолёта), лебёдка (закладка)."""

    def __init__(self, scene, canvas, camera_config: CameraConfig) -> None:
        self._config = camera_config
        self.camera = BABYLON.ArcRotateCamera.new(
            "cam",
            camera_config.alpha,
            camera_config.beta,
            camera_config.radius,
            BABYLON.Vector3.new(0, 2, 0),
            scene,
        )
        self.camera.attachControl(canvas, True)
        self.camera.lowerRadiusLimit = camera_config.radius_min
        self.camera.upperRadiusLimit = camera_config.radius_max
        self._mode = CameraMode.FLIGHT

    def CameraConfigSet(self, camera_config: CameraConfig) -> None:
        """Применить настройки камеры (из world.json, после загрузки)."""
        self._config = camera_config
        self.camera.lowerRadiusLimit = camera_config.radius_min
        self.camera.upperRadiusLimit = camera_config.radius_max
        self.reset()

    def reset(self) -> None:
        """Сброс камеры в режим полёта (после выхода из геймплея)."""
        self._mode = CameraMode.FLIGHT
        self.camera.alpha = self._config.alpha
        self.camera.beta = self._config.beta
        self.camera.radius = self._config.radius
        self.camera.target = BABYLON.Vector3.new(0, 2, 0)

    def update(self, report, mode: CameraMode) -> None:
        # Закладка на мультиплеер: камера следует за отчётом локального
        # вертолёта; GameplayScene передаёт сюда report local_id.
        x, y, z = report.position_3d
        yaw = report.rotation_3d[0]
        target = BABYLON.Vector3.new(x, z, y)

        # target всегда следует за вертолётом (в LOOK — вокруг него)
        self.camera.target.copyFrom(target)

        if mode == CameraMode.LOOK:
            # Обзор: alpha/beta/radius управляются игроком (attachControl),
            # target остаётся на вертолёте — отцепить нельзя.
            if self._mode != CameraMode.LOOK:
                self._mode = CameraMode.LOOK
            return

        if mode == CameraMode.WINCH:
            # Закладка: камера следует за крюком лебёдки (не реализовано).
            self._mode = CameraMode.WINCH
            return

        # FLIGHT: камера за вертолётом, чуть сверху; при входе из LOOK/WINCH
        # beta/radius сбрасываются к настройкам полёта.
        if self._mode != CameraMode.FLIGHT:
            self.camera.beta = self._config.beta
            self.camera.radius = self._config.radius
            self._mode = CameraMode.FLIGHT
        self.camera.alpha = -yaw - math.pi / 2