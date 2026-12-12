from ..contracts.action_frame import ActionFrame, VerticalIntent, WinchIntent
from ..contracts.input_state import InputState
from ..contracts.intent import Intent


class GameplayInputMapper:
    """InputState → ActionFrame. Игровая логика, не зависит от движка."""

    @staticmethod
    def _axis_or_active(state: InputState, positive: Intent, negative: Intent) -> float:
        pos = state.value(positive)
        neg = state.value(negative)
        # Если значение не задано (0.0) — используем active как 1.0/0.0
        if pos == 0.0 and state.active(positive):
            pos = 1.0
        if neg == 0.0 and state.active(negative):
            neg = 1.0
        return pos - neg

    def map(self, state: InputState) -> ActionFrame:
        forward = self._axis_or_active(state, Intent.FORWARD, Intent.BACKWARD)
        strafe = self._axis_or_active(state, Intent.STRAFE_RIGHT, Intent.STRAFE_LEFT)
        yaw = self._axis_or_active(state, Intent.YAW_RIGHT, Intent.YAW_LEFT)

        if state.active(Intent.ASCEND):
            vertical = VerticalIntent.ASCEND
        elif state.active(Intent.DESCEND):
            vertical = VerticalIntent.DESCEND
        elif state.active(Intent.LAND):
            vertical = VerticalIntent.LAND
        else:
            vertical = VerticalIntent.HOLD

        if state.active(Intent.WINCH_LOWER):
            winch = WinchIntent.LOWER
        elif state.active(Intent.WINCH_RAISE):
            winch = WinchIntent.RAISE
        else:
            winch = WinchIntent.NONE

        return ActionFrame(
            forward=forward,
            strafe=strafe,
            yaw=yaw,
            vertical=vertical,
            winch=winch,
            interact=state.active(Intent.INTERACT),
            toggle_map=state.active(Intent.TOGGLE_MAP),
            look_around=state.active(Intent.LOOK_AROUND),
        )