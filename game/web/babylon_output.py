from browser import window
from ..logic.game_state import GameState
from ..logic.physics_report import PhysicsReport
from ..map.world_map import WorldMap
import math


BABYLON = window.BABYLON


class BabylonOutput:
    def __init__(self, scene, state: GameState, world_map: WorldMap) -> None:
        self.scene = scene
        self.state = state
        self.map = world_map

        ## Вертолёт — простой куб
        #self.heli_mesh = BABYLON.MeshBuilder.CreateBox(
        #    "heli", {"width": 2.0, "height": 1.0, "depth": 3.0}, scene
        #)
        #mat = BABYLON.StandardMaterial.new("heliMat", scene)
        #mat.diffuseColor = BABYLON.Color3.new(0.2, 0.6, 0.9)
        #self.heli_mesh.material = mat
        
        # Вертолёт — пирамида (конус с diameterTop=0), нос смотрит вперёд
        self.heli_mesh = BABYLON.MeshBuilder.CreateCylinder(
            "heli",
            {
                "diameterBottom": 2.0,   # основание
                "diameterTop": 0.0,      # вершина (нос)
                "height": 3.0,           # длина от основания до носа
                "tessellation": 4,       # 4 грани — пирамида
            },
            scene,
        )
        # По умолчанию конус стоит вертикально (вершина вверх).
        # Поворачиваем на 90° вокруг X, чтобы вершина смотрела вперёд (вдоль +Z локально).
        self.heli_mesh.rotation.x = math.pi / 2

        mat = BABYLON.StandardMaterial.new("heliMat", scene)
        mat.diffuseColor = BABYLON.Color3.new(0.2, 0.6, 0.9)
        self.heli_mesh.material = mat

        # Земля — плоскость на высоте 0 (море)
        ground = BABYLON.MeshBuilder.CreateGround("sea", {"width": 400, "height": 400}, scene)
        gmat = BABYLON.StandardMaterial.new("seaMat", scene)
        gmat.diffuseColor = BABYLON.Color3.new(0.1, 0.2, 0.35)
        ground.material = gmat

        # Остров — куб, верх на высоте 2
        island = BABYLON.MeshBuilder.CreateBox(
            "island", {"width": 100, "height": 2, "depth": 100}, scene
        )
        island.position = BABYLON.Vector3.new(0, 1, 0)   # верх на z=2 (Babylon Y-up!)
        imat = BABYLON.StandardMaterial.new("islandMat", scene)
        imat.diffuseColor = BABYLON.Color3.new(0.2, 0.5, 0.25)
        island.material = imat

        # Площадка — плоский диск
        pad = BABYLON.MeshBuilder.CreateCylinder(
            "pad", {"diameter": 40, "height": 0.1}, scene
        )
        pad.position = BABYLON.Vector3.new(0, 2.05, 0)
        pmat = BABYLON.StandardMaterial.new("padMat", scene)
        pmat.diffuseColor = BABYLON.Color3.new(0.8, 0.8, 0.2)
        pad.material = pmat

    def sync(self, report: PhysicsReport) -> None:
        # Babylon: Y — вверх, Z — глубина. Наша логика: Z — вверх.
        x, y, z = report.position_3d
        self.heli_mesh.position = BABYLON.Vector3.new(x, z, y)
        yaw = report.rotation_3d[0]
        self.heli_mesh.rotation.y = yaw

    def hud(self, report: PhysicsReport) -> dict:
        h = self.state.helicopter
        return {
            "hp": round(h.hp, 1),
            "fuel": round(h.fuel, 1),
            "slots_free": self.state.slots_free(),
            "storm": round(self.state.storm_remaining, 1),
            "outcome": self.state.outcome.name,
            "reason": self.state.crash_reason,
            "pos_x": round(h.map_position[0], 1),
            "pos_y": round(h.map_position[1], 1),
            "yaw": round(h.rotation[0], 2),
            "landed": h.is_landed,
            "ground": h.ground_contact or "-",
            "altitude": round(report.position_3d[2], 1),
            "vz": round(report.velocity_3d[2], 2),
        }
