from .action_frame import ActionFrame, VerticalIntent, WinchIntent
from .input_state import InputState
from .intent import Intent


class GameplayInputMapper:
    """InputState → ActionFrame. Игровая логика, не зависит от движка."""

    @staticmethod
    def _axis_or_active(state: InputState, positive: Intent, negative: Intent) -> float:
        pos = state.axis(positive) if positive in state.axes else float(state.is_active(positive))
        neg = state.axis(negative) if negative in state.axes else float(state.is_active(negative))
        return pos - neg

    def map(self, state: InputState) -> ActionFrame:
        forward = self._axis_or_active(state, Intent.FORWARD, Intent.BACKWARD)
        strafe = self._axis_or_active(state, Intent.STRAFE_RIGHT, Intent.STRAFE_LEFT)
        yaw = self._axis_or_active(state, Intent.YAW_RIGHT, Intent.YAW_LEFT)

        if state.is_active(Intent.ASCEND):
            vertical = VerticalIntent.ASCEND
        elif state.is_active(Intent.DESCEND):
            vertical = VerticalIntent.DESCEND
        elif state.is_active(Intent.LAND):
            vertical = VerticalIntent.LAND
        else:
            vertical = VerticalIntent.HOLD

        if state.is_active(Intent.WINCH_LOWER):
            winch = WinchIntent.LOWER
        elif state.is_active(Intent.WINCH_RAISE):
            winch = WinchIntent.RAISE
        else:
            winch = WinchIntent.NONE

        return ActionFrame(
            forward=forward,
            strafe=strafe,
            yaw=yaw,
            vertical=vertical,
            winch=winch,
            interact=state.is_active(Intent.INTERACT),
            toggle_map=state.is_active(Intent.TOGGLE_MAP),
            look_around=state.is_active(Intent.LOOK_AROUND),
        )