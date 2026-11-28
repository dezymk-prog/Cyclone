from .world_map import WorldMap, HeightCell, LandingPadData


def build_test_map() -> WorldMap:
    m = WorldMap(cell_size=10.0)

    # Остров: клетки x in [-5, 5], y in [-5, 5] — суша высотой 2
    for cx in range(-5, 6):
        for cy in range(-5, 6):
            m.height_cells[(cx, cy)] = HeightCell(cx, cy, height=2.0, is_water=False)

    # Склон: клетки x in [6, 8], y in [-2, 2] — высота растёт 2..6
    for i, cx in enumerate(range(6, 9)):
        for cy in range(-2, 3):
            m.height_cells[(cx, cy)] = HeightCell(
                cx, cy, height=2.0 + i * 2.0, is_water=False
            )

    # Площадка на суше: квадрат 40x40 вокруг (0, 0), высота 2
    pad_poly = ((-20.0, -20.0), (20.0, -20.0), (20.0, 20.0), (-20.0, 20.0))
    m.landing_pads["pad_main"] = LandingPadData(
        id="pad_main",
        polygon=pad_poly,
        height=2.0,
        has_fuel=True,
        is_mainland=True,
    )

    # Зона выгрузки рядом (для будущего)
    drop_poly = ((30.0, 30.0), (60.0, 30.0), (60.0, 60.0), (30.0, 60.0))
    from .world_map import DropZoneData
    m.drop_zones["drop_main"] = DropZoneData(id="drop_main", polygon=drop_poly)

    return m

