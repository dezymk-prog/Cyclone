from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class HeightCell:
    x: int
    y: int
    height: float          # высота суши над уровнем моря; для воды не используется
    is_water: bool
    water_level: float = 0.0    # уровень поверхности воды (для воды)
    bottom_height: float = 0.0  # уровень дна (для воды); для суши не используется

@dataclass(frozen=True)
class LandingPadData:
    id: str
    polygon: tuple[tuple[float, float], ...]
    height: float
    has_fuel: bool
    is_mainland: bool


@dataclass(frozen=True)
class DropZoneData:
    id: str
    polygon: tuple[tuple[float, float], ...]


@dataclass
class WorldMap:
    cell_size: float = 10.0
    height_cells: dict[tuple[int, int], HeightCell] = field(default_factory=dict)
    landing_pads: dict[str, LandingPadData] = field(default_factory=dict)
    drop_zones: dict[str, DropZoneData] = field(default_factory=dict)

    def _cell_key(self, x: float, y: float) -> tuple[int, int]:
        return (int(x // self.cell_size), int(y // self.cell_size))

    def height_at(self, x: float, y: float) -> float:
        """Высота суши. Для воды возвращает 0.0 (не используется)."""
        key = self._cell_key(x, y)
        cell = self.height_cells.get(key)
        if cell is None or cell.is_water:
            return 0.0
        return cell.height

    def water_level_at(self, x: float, y: float) -> Optional[float]:
        key = self._cell_key(x, y)
        cell = self.height_cells.get(key)
        if cell is None or not cell.is_water:
            return None
        return cell.water_level

    def bottom_height_at(self, x: float, y: float) -> Optional[float]:
        """Уровень дна. Для суши возвращает None."""
        key = self._cell_key(x, y)
        cell = self.height_cells.get(key)
        if cell is None or not cell.is_water:
            return None
        return cell.bottom_height

    def is_water_at(self, x: float, y: float) -> bool:
        key = self._cell_key(x, y)
        cell = self.height_cells.get(key)
        return cell.is_water if cell else True

    def water_level_at(self, x: float, y: float) -> Optional[float]:
        key = self._cell_key(x, y)
        cell = self.height_cells.get(key)
        if cell is None or not cell.is_water:
            return None
        return cell.water_level

    def landing_pad_at(self, x: float, y: float) -> Optional[LandingPadData]:
        for pad in self.landing_pads.values():
            if self._point_in_polygon(x, y, pad.polygon):
                return pad
        return None

    def drop_zone_at(self, x: float, y: float) -> Optional[DropZoneData]:
        for zone in self.drop_zones.values():
            if self._point_in_polygon(x, y, zone.polygon):
                return zone
        return None

    @staticmethod
    def _point_in_polygon(x: float, y: float, polygon) -> bool:
        inside = False
        n = len(polygon)
        j = n - 1
        for i in range(n):
            xi, yi = polygon[i]
            xj, yj = polygon[j]
            if ((yi > y) != (yj > y)) and (
                x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi
            ):
                inside = not inside
            j = i
        return inside

