from ..contracts.input_state import InputState
from ..contracts.intent import Intent
from ..contracts.menu_action import MenuAction


class MenuInputMapper:
    """InputState → MenuAction. Логика меню, не зависит от движка."""

    def map(self, state: InputState) -> MenuAction:
        return MenuAction(
            up=state.active(Intent.MENU_UP),
            down=state.active(Intent.MENU_DOWN),
            left=state.active(Intent.MENU_LEFT),
            right=state.active(Intent.MENU_RIGHT),
            select=state.active(Intent.MENU_SELECT),
            back=state.active(Intent.MENU_BACK),
        )