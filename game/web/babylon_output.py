from browser import window
from ..logic.game_state import GameState
from ..contracts.physics_report import PhysicsReport
from ..map.world_map import WorldMap
from ..output.i_output_adapter import IOutputAdapter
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

        # --- 3D: вертолёты (dict[id, mesh]) ---
        # Сейчас — один (local_id). Закладка на мультиплеер: сцена загрузки
        # положит сюда меши всех вертолётов (локального и других игроков).
        self._heli_meshes: dict[str, object] = {}

        # 3D-меши по умолчанию скрыты — показываются в render_gameplay
        self._set_3d_visible(False)

        # --- 2D: Babylon GUI (полноэкранный слой поверх 3D) ---
        self._ui = window.createFullscreenUI("ui", True, scene)
        self._ui_elements = []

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
        for m in self._heli_meshes.values():
            m.isVisible = visible

    def _make_fallback_mesh(self, helicopter_id: str):
        """Аварийная пирамида: используется, только если модель не загружена.
        В норме меш приходит из сцены загрузки через set_helicopter_mesh(id, mesh)."""
        mesh = BABYLON.MeshBuilder.CreateCylinder(
            f"heli_{helicopter_id}",
            {
                "diameterBottom": 2.0,
                "diameterTop": 0.0,
                "height": 3.0,
                "tessellation": 4,
            },
            self.scene,
        )
        mesh.rotation.x = math.pi / 2
        mat = BABYLON.StandardMaterial.new(f"heliMat_{helicopter_id}", self.scene)
        mat.diffuseColor = BABYLON.Color3.new(0.2, 0.6, 0.9)
        mesh.material = mat
        return mesh

    def _sync_one(self, helicopter_id: str, report: PhysicsReport) -> None:
        mesh = self._heli_meshes.get(helicopter_id)
        if mesh is None:
            mesh = self._make_fallback_mesh(helicopter_id)
            self._heli_meshes[helicopter_id] = mesh
        x, y, z = report.position_3d
        mesh.position = BABYLON.Vector3.new(x, z, y)
        mesh.rotation.y = report.rotation_3d[0]

    # ---------- IOutputAdapter: 3D ----------
    def render_gameplay(self, state: GameState,
                        reports: dict[str, PhysicsReport]) -> None:
        self._set_3d_visible(True)
        self._clear_2d()
        for helicopter_id, report in reports.items():
            self._sync_one(helicopter_id, report)

    # ---------- IOutputAdapter: 2D (Babylon GUI) ----------
    def begin_2d(self) -> None:
        self._set_3d_visible(False)
        self._clear_2d()

    def end_2d(self) -> None:
        pass

    def _clear_2d(self) -> None:
        for el in self._ui_elements:
            self._ui.removeControl(el)
        self._ui_elements.clear()

    def draw_text(self, x: float, y: float, text: str, size: float, color,
                  align: str = "left") -> None:
        sh = window.innerHeight
        px_y = int(y * sh)
        px_size = int(size * sh)
        css_color = self._color_to_css(color)

        if align == "center":
            el = window.createGuiText(
                self._ui, text, 0, px_y, px_size, css_color, "center"
            )
        elif align == "right":
            el = window.createGuiText(
                self._ui, text, 0, px_y, px_size, css_color, "right"
            )
        else:
            sw = window.innerWidth
            px_x = int(x * sw)
            el = window.createGuiText(
                self._ui, text, px_x, px_y, px_size, css_color, "left"
            )
        self._ui_elements.append(el)

    def draw_rect(self, x, y, w, h, color):
        sw = window.innerWidth
        sh = window.innerHeight
        px_x = int(x * sw)
        px_y = int(y * sh)
        px_w = int(w * sw)
        px_h = int(h * sh)
        css_color = self._color_to_css(color)
        el = window.createGuiRect(self._ui, px_x, px_y, f"{px_w}px", f"{px_h}px", css_color)
        self._ui_elements.append(el)

    def draw_progress_bar(self, x: float, y: float, w: float, h: float, value: float, color) -> None:
        self.draw_rect(x, y, w, h, (0.2, 0.2, 0.2, 1.0))
        fill_w = w * max(0.0, min(1.0, value))
        if fill_w > 0.0:
            self.draw_rect(x, y, fill_w, h, color)

    @staticmethod
    def _color_to_css(color) -> str:
        r, g, b, a = color
        return f"rgba({int(r*255)},{int(g*255)},{int(b*255)},{a})"

    def set_helicopter_mesh(self, helicopter_id: str, mesh) -> None:
        """Положить/заменить меш вертолёта по id.
        Закладка на мультиплеер: сцена загрузки вызовет для каждого
        вертолёта (локального и других игроков)."""
        old = self._heli_meshes.get(helicopter_id)
        if old is not None:
            old.dispose()
        self._heli_meshes[helicopter_id] = mesh