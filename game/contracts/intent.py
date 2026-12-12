from enum import Enum, auto


class Intent(Enum):
    # Игровые
    FORWARD = auto()
    BACKWARD = auto()
    STRAFE_LEFT = auto()
    STRAFE_RIGHT = auto()
    YAW_LEFT = auto()
    YAW_RIGHT = auto()
    ASCEND = auto()
    DESCEND = auto()
    LAND = auto()
    WINCH_LOWER = auto()
    WINCH_RAISE = auto()
    INTERACT = auto()
    TOGGLE_MAP = auto()
    LOOK_AROUND = auto()

    # Меню
    MENU_UP = auto()
    MENU_DOWN = auto()
    MENU_LEFT = auto()
    MENU_RIGHT = auto()
    MENU_SELECT = auto()
    MENU_BACK = auto()

    # Общие
    POINTER_CLICK = auto()
    TOGGLE_MOUSE_CAPTURE = auto()
