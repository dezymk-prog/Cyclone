# game/web/camera_controller.py — веб-адаптер камеры
from browser import window
import math

BABYLON = window.BABYLON


class WebCameraController:
    """Камера с двумя режимами: следование за вертолётом и обзор."""

    def __init__(self, scene, canvas) -> None:
        self.camera = BABYLON.ArcRotateCamera.new(
            "cam",
            -math.pi / 2,      # alpha: начальный угол вокруг вертикали
            math.pi / 3,       # beta: угол от вертикали (сверху-сбоку)
            40.0,              # radius: расстояние до вертолёта
            BABYLON.Vector3.new(0, 2, 0),   # target: начальная цель
            scene,
        )
        self.camera.attachControl(canvas, True)
        self.camera.lowerRadiusLimit = 10.0
        self.camera.upperRadiusLimit = 100.0
        self._mode = "follow"   # "follow" | "look"

    def update(self, report, look_around: bool) -> None:
        x, y, z = report.position_3d
        yaw = report.rotation_3d[0]
        target = BABYLON.Vector3.new(x, z, y)

        # target всегда следует за вертолётом
        self.camera.target.copyFrom(target)

        if look_around:
            # Режим обзора: alpha управляется мышью (attachControl),
            # мы не перезаписываем его из yaw
            self._mode = "look"
        else:
            # Режим следования: alpha привязан к yaw, камера сзади носа
            self.camera.alpha = -yaw - math.pi / 2
            self._mode = "follow"
