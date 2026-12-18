"""Константы мира (физические, камера, старт)."""
import math

# Гравитация
GRAVITY = -9.81

# Вода
SEA_LEVEL = 0.0
SINK_SPEED = -1.0

# Сопротивление (drag)
DRAG = 0.6

# Шторм
STORM_DURATION = 300.0

# Стартовая позиция вертолёта (x, y, z)
START_POS = (0.0, 0.0, 6.0)

# Камера
CAMERA_ALPHA = -math.pi / 2
CAMERA_BETA = math.pi / 3
CAMERA_RADIUS = 40.0
CAMERA_RADIUS_MIN = 10.0
CAMERA_RADIUS_MAX = 100.0
