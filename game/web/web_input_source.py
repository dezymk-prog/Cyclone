# game/web/web_input_source.py — веб-адаптер
from browser import document
from game.logic.action_frame import ActionFrame, VerticalIntent, WinchIntent
from game.logic.input_config import InputConfig, GameAction, Binding


class WebInputSource:
    def __init__(self, config: InputConfig) -> None:
        self._config = config
        self._keys: set[str] = set()
        # Обратное отображение: "keyw" → [FORWARD, ...]
        self._key_to_actions: dict[str, list[GameAction]] = {}
        for action, bindings in config.bindings.items():
            for b in bindings:
                if b.device == "key":
                    self._key_to_actions.setdefault(b.code.lower(), []).append(action)
        document.bind("keydown", self._on_keydown)
        document.bind("keyup", self._on_keyup)

    def _on_keydown(self, ev) -> None:
        code = (getattr(ev, "code", "") or getattr(ev, "key", "")).lower()
        self._keys.add(code)

    def _on_keyup(self, ev) -> None:
        code = (getattr(ev, "code", "") or getattr(ev, "key", "")).lower()
        self._keys.discard(code)

    def _is_action_active(self, action: GameAction) -> bool:
        for b in self._config.for_action(action):
            if b.device == "key" and b.code.lower() in self._keys:
                return True
        return False

    def read_frame(self) -> ActionFrame:
        forward = float(self._is_action_active(GameAction.FORWARD)) - float(self._is_action_active(GameAction.BACKWARD))
        strafe = float(self._is_action_active(GameAction.STRAFE_RIGHT)) - float(self._is_action_active(GameAction.STRAFE_LEFT))
        yaw = float(self._is_action_active(GameAction.YAW_RIGHT)) - float(self._is_action_active(GameAction.YAW_LEFT))

        if self._is_action_active(GameAction.ASCEND):
            vertical = VerticalIntent.ASCEND
        elif self._is_action_active(GameAction.DESCEND):
            vertical = VerticalIntent.DESCEND
        elif self._is_action_active(GameAction.LAND):
            vertical = VerticalIntent.LAND
        else:
            vertical = VerticalIntent.HOLD

        if self._is_action_active(GameAction.WINCH_LOWER):
            winch = WinchIntent.LOWER
        elif self._is_action_active(GameAction.WINCH_RAISE):
            winch = WinchIntent.RAISE
        else:
            winch = WinchIntent.NONE

        return ActionFrame(
            forward=forward,
            strafe=strafe,
            yaw=yaw,
            vertical=vertical,
            winch=winch,
            interact=self._is_action_active(GameAction.INTERACT),
            toggle_map=self._is_action_active(GameAction.TOGGLE_MAP),
            look_around=self._is_action_active(GameAction.LOOK_AROUND),
        )

