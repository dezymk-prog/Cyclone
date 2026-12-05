from browser import window, document, html
from ..logic.game_state import GameState
from ..logic.physics_report import PhysicsReport
from ..map.world_map import WorldMap
from ..logic.i_output_adapter import IOutputAdapter
import math


BABYLON = window.BABYLON


class BabylonOutput(IOutputAdapter):
    def __init__(self, scene, state: GameState, world_map: WorldMap) -> None:
        self.scene = scene
        self.state = state
        self.map = world_map

        # --- 3D: карта ---
        self._map_meshes = []
        self._build_map_meshes()

        # --- 3D: вертолёт ---
        self.heli_mesh = BABYLON.MeshBuilder.CreateCylinder(
            "heli",
            {
                "diameterBottom": 2.0,
                "diameterTop": 0.0,
                "height": 3.0,
                "tessellation": 4,
            },
            scene,
        )
        self.heli_mesh.rotation.x = math.pi / 2
        mat = BABYLON.StandardMaterial.new("heliMat", scene)
        mat.diffuseColor = BABYLON.Color3.new(0.2, 0.6, 0.9)
        self.heli_mesh.material = mat

        # 3D-меши по умолчанию скрыты — показываются в render_gameplay
        self._set_3d_visible(False)

        # --- 2D: HTML-слой поверх canvas ---
        self._ui = html.DIV()
        self._ui.style = (
            "position:absolute;top:0;left:0;width:100%;height:100%;"
            "pointer-events:none;z-index:10;"
        )
        document.body <= self._ui

    # ---------- 3D ----------
    def _build_map_meshes(self) -> None:
        for (cx, cy), cell in self.map.height_cells.items():
            wx = (cx + 0.5) * self.map.cell_size
            wy = (cy + 0.5) * self.map.cell_size
            h = cell.water_level if cell.is_water else cell.height
            h = max(h, 0.1)

            box = BABYLON.MeshBuilder.CreateBox(
                f"cell_{cx}_{cy}",
                {"width": self.map.cell_size, "height": h, "depth": self.map.cell_size},
                self.scene,
            )
            box.position = BABYLON.Vector3.new(wx, h / 2.0, wy)
            mat = BABYLON.StandardMaterial.new(f"mat_{cx}_{cy}", self.scene)
            mat.diffuseColor = self._color_for_cell(cell, cx, cy)
            box.material = mat
            self._map_meshes.append(box)

    def _color_for_cell(self, cell, cx: int, cy: int):
        pad = self.map.landing_pad_at(
            (cx + 0.5) * self.map.cell_size,
            (cy + 0.5) * self.map.cell_size,
        )
        if pad is not None:
            return BABYLON.Color3.new(0.8, 0.8, 0.2)
        if cell.is_water:
            if cell.water_level > 0.0:
                return BABYLON.Color3.new(0.3, 0.6, 0.9)
            return BABYLON.Color3.new(0.1, 0.2, 0.35)
        cs = self.map.cell_size
        neighbors = [
            self.map.height_at((cx + 1 + 0.5) * cs, (cy + 0.5) * cs),
            self.map.height_at((cx - 1 + 0.5) * cs, (cy + 0.5) * cs),
            self.map.height_at((cx + 0.5) * cs, (cy + 1 + 0.5) * cs),
            self.map.height_at((cx + 0.5) * cs, (cy - 1 + 0.5) * cs),
        ]
        if any(abs(n - cell.height) > 0.1 for n in neighbors):
            return BABYLON.Color3.new(0.5, 0.35, 0.2)
        return BABYLON.Color3.new(0.2, 0.5, 0.25)

    def _set_3d_visible(self, visible: bool) -> None:
        for m in self._map_meshes:
            m.isVisible = visible
        self.heli_mesh.isVisible = visible

    def sync(self, report: PhysicsReport) -> None:
        x, y, z = report.position_3d
        self.heli_mesh.position = BABYLON.Vector3.new(x, z, y)
        yaw = report.rotation_3d[0]
        self.heli_mesh.rotation.y = yaw

    # ---------- IOutputAdapter: 3D ----------
    def render_gameplay(self, state: GameState, report: PhysicsReport) -> None:
        self._set_3d_visible(True)
        self._clear_2d()
        self.sync(report)

    # ---------- IOutputAdapter: 2D (HTML/DOM) ----------
    def begin_2d(self) -> None:
        self._set_3d_visible(False)
        self._clear_2d()

    def end_2d(self) -> None:
        pass

    def _clear_2d(self) -> None:
        # Удаляем всех детей контейнера
        while self._ui.firstChild:
            self._ui.removeChild(self._ui.firstChild)

    def draw_text(self, x: float, y: float, text: str, size: float, color) -> None:
        el = html.SPAN()
        el.text = text
        px_size = int(size * window.innerHeight)
        el.style = (
            f"position:absolute;"
            f"left:{x * 100:.2f}%;"
            f"top:{y * 100:.2f}%;"
            f"transform:translate(-50%,-50%);"
            f"font-size:{px_size}px;"
            f"font-family:monospace;"
            f"color:{self._color_to_css(color)};"
            f"white-space:nowrap;"
        )
        self._ui <= el

    def draw_rect(self, x: float, y: float, w: float, h: float, color) -> None:
        el = html.DIV()
        el.style = (
            f"position:absolute;"
            f"left:{x * 100:.2f}%;"
            f"top:{y * 100:.2f}%;"
            f"width:{w * 100:.2f}%;"
            f"height:{h * 100:.2f}%;"
            f"background:{self._color_to_css(color)};"
        )
        self._ui <= el

    def draw_progress_bar(self, x: float, y: float, w: float, h: float, value: float, color) -> None:
        # Фон
        self.draw_rect(x, y, w, h, (0.2, 0.2, 0.2, 1.0))
        # Заполнение
        fill_w = w * max(0.0, min(1.0, value))
        if fill_w > 0.0:
            self.draw_rect(x, y, fill_w, h, color)

    @staticmethod
    def _color_to_css(color) -> str:
        r, g, b, a = color
        return f"rgba({int(r*255)},{int(g*255)},{int(b*255)},{a})"