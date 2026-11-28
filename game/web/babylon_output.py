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

        # --- Карта: куб на каждую клетку ---
        self._build_map_meshes()

        # --- Вертолёт: пирамида (конус с diameterTop=0), нос смотрит вперёд ---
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

    def _build_map_meshes(self) -> None:
        for (cx, cy), cell in self.map.height_cells.items():
            wx = (cx + 0.5) * self.map.cell_size
            wy = (cy + 0.5) * self.map.cell_size
            h = cell.water_level if cell.is_water else cell.height
            h = max(h, 0.1)  # чтобы куб не был нулевой высоты

            box = BABYLON.MeshBuilder.CreateBox(
                f"cell_{cx}_{cy}",
                {
                    "width": self.map.cell_size,
                    "height": h,
                    "depth": self.map.cell_size,
                },
                self.scene,
            )
            # Babylon: Y — вверх, Z — глубина. Логика: x, y — плоскость, z — высота.
            # Верх куба на высоте h: центр на h/2.
            box.position = BABYLON.Vector3.new(wx, h / 2.0, wy)

            mat = BABYLON.StandardMaterial.new(f"mat_{cx}_{cy}", self.scene)
            mat.diffuseColor = self._color_for_cell(cell, cx, cy)
            box.material = mat

    def _color_for_cell(self, cell, cx: int, cy: int):
        # Площадка?
        pad = self.map.landing_pad_at(
            (cx + 0.5) * self.map.cell_size,
            (cy + 0.5) * self.map.cell_size,
        )
        if pad is not None:
            return BABYLON.Color3.new(0.8, 0.8, 0.2)   # жёлтый

        if cell.is_water:
            if cell.water_level > 0.0:
                return BABYLON.Color3.new(0.3, 0.6, 0.9)   # озеро — голубой
            return BABYLON.Color3.new(0.1, 0.2, 0.35)      # море — тёмно-синий

        # Склон? Проверяем соседей по высоте
        cs = self.map.cell_size
        neighbors = [
            self.map.height_at((cx + 1 + 0.5) * cs, (cy + 0.5) * cs),
            self.map.height_at((cx - 1 + 0.5) * cs, (cy + 0.5) * cs),
            self.map.height_at((cx + 0.5) * cs, (cy + 1 + 0.5) * cs),
            self.map.height_at((cx + 0.5) * cs, (cy - 1 + 0.5) * cs),
        ]
        if any(abs(n - cell.height) > 0.1 for n in neighbors):
            return BABYLON.Color3.new(0.5, 0.35, 0.2)   # склон — коричневый

        return BABYLON.Color3.new(0.2, 0.5, 0.25)        # суша — зелёный

    def sync(self, report: PhysicsReport) -> None:
        # Babylon: Y — вверх, Z — глубина. Наша логика: Z — вверх.
        x, y, z = report.position_3d
        self.heli_mesh.position = BABYLON.Vector3.new(x, z, y)
        yaw = report.rotation_3d[0]
        self.heli_mesh.rotation.y = yaw

    def hud(self, report: PhysicsReport) -> dict:
        h = self.state.helicopter
        cfg = self.state.config
        return {
            "hp": round(h.hp, 1),
            "hp_max": cfg.max_hp,
            "fuel": round(h.fuel, 1),
            "fuel_max": cfg.max_fuel,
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
            "vz_max": 10.0,
        }