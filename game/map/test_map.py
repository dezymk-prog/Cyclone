from .world_map import WorldMap, HeightCell, LandingPadData, DropZoneData


CELL_SIZE = 10.0


def _fill_rect(m: WorldMap, x0: int, x1: int, y0: int, y1: int,
               height: float, is_water: bool = False,
               water_level: float = 0.0) -> None:
    for cx in range(x0, x1 + 1):
        for cy in range(y0, y1 + 1):
            m.height_cells[(cx, cy)] = HeightCell(
                cx, cy, height=height, is_water=is_water, water_level=water_level
            )


def _fill_water(m: WorldMap, x0: int, x1: int, y0: int, y1: int,
                water_level: float = 0.0, bottom_height: float = -5.0) -> None:
    for cx in range(x0, x1 + 1):
        for cy in range(y0, y1 + 1):
            m.height_cells[(cx, cy)] = HeightCell(
                cx, cy, height=0.0, is_water=True,
                water_level=water_level, bottom_height=bottom_height
            )

def build_test_map() -> WorldMap:
    m = WorldMap(cell_size=CELL_SIZE)

    # --- Материк ---
    _fill_rect(m, -15, -5, -15, 15, height=2.0)

    # Озеро на материке (выше уровня моря)
    _fill_water(m, -12, -10, 5, 7, water_level=2.5, bottom_height=2.0)

    # Площадка на материке
    pad_main_poly = (
        (-14.0 * CELL_SIZE, -2.0 * CELL_SIZE),
        (-6.0 * CELL_SIZE, -2.0 * CELL_SIZE),
        (-6.0 * CELL_SIZE, 2.0 * CELL_SIZE),
        (-14.0 * CELL_SIZE, 2.0 * CELL_SIZE),
    )
    m.landing_pads["pad_main"] = LandingPadData(
        id="pad_main", polygon=pad_main_poly, height=2.0,
        has_fuel=True, is_mainland=True,
    )

    # Зона выгрузки на материке
    drop_main_poly = (
        (-4.0 * CELL_SIZE, 8.0 * CELL_SIZE),
        (0.0 * CELL_SIZE, 8.0 * CELL_SIZE),
        (0.0 * CELL_SIZE, 12.0 * CELL_SIZE),
        (-4.0 * CELL_SIZE, 12.0 * CELL_SIZE),
    )
    m.drop_zones["drop_main"] = DropZoneData(id="drop_main", polygon=drop_main_poly)

    # --- Большой остров ---
    _fill_rect(m, 5, 15, -10, 0, height=2.0)

    # Склон на большом острове
    for i, cx in enumerate(range(12, 16)):
        for cy in range(0, 4):
            m.height_cells[(cx, cy)] = HeightCell(
                cx, cy, height=2.0 + i * 2.0, is_water=False
            )

    # Площадка на большом острове
    pad_island_poly = (
        (7.0 * CELL_SIZE, -8.0 * CELL_SIZE),
        (13.0 * CELL_SIZE, -8.0 * CELL_SIZE),
        (13.0 * CELL_SIZE, -2.0 * CELL_SIZE),
        (7.0 * CELL_SIZE, -2.0 * CELL_SIZE),
    )
    m.landing_pads["pad_island"] = LandingPadData(
        id="pad_island", polygon=pad_island_poly, height=2.0,
        has_fuel=False, is_mainland=False,
    )

    # --- Маленький остров 1 (с грузом) ---
    _fill_rect(m, 5, 8, 8, 11, height=2.0)

    # --- Маленький остров 2 (с грузом) ---
    _fill_rect(m, -5, -3, 12, 14, height=2.0)

    # --- Вода вокруг ---
    # Заполняем всё, что не суша, водой
    # (если клетка уже есть в height_cells — пропускаем)
    for cx in range(-20, 21):
        for cy in range(-20, 21):
            if (cx, cy) not in m.height_cells:
                m.height_cells[(cx, cy)] = HeightCell(
                    cx, cy, height=0.0, is_water=True,
                    water_level=0.0, bottom_height=-5.0
                )
    return m