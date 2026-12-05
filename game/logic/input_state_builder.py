from .i_input_source import IInputSource
from .input_config import InputConfig
from .input_state import InputState, AxisState
from .intent import Intent


class InputStateBuilder:
    """Применяет один или несколько InputConfig к физическим сигналам источника."""

    PRESS_THRESHOLD = 0.7
    RELEASE_THRESHOLD = 0.3

    def __init__(self) -> None:
        self._by_name = {i.name: i for i in Intent}
        self._axis_active: dict[Intent, bool] = {}

    def build(self, source: IInputSource, configs: list[InputConfig]) -> InputState:
        active_codes = source.get_active_codes()
        axis_values = source.get_axis_values()
        axes: dict[Intent, AxisState] = {}

        for config in configs:
            for intent_name, bindings in config.bindings.items():
                intent = self._by_name.get(intent_name)
                if intent is None:
                    continue
                for b in bindings:
                    if b.device in ("key", "mouse_button", "gamepad_button"):
                        value = 1.0 if b.code.lower() in active_codes else 0.0
                        active = value > 0.0
                    elif b.device in ("mouse_axis", "gamepad_axis"):
                        value = axis_values.get(b.code.lower(), 0.0) * b.sign
                        abs_val = abs(value)
                        prev = self._axis_active.get(intent, False)
                        if abs_val > self.PRESS_THRESHOLD:
                            active = True
                        elif abs_val < self.RELEASE_THRESHOLD:
                            active = False
                        else:
                            active = prev
                        self._axis_active[intent] = active
                    else:
                        continue

                    prev_state = axes.get(intent)
                    if prev_state is None:
                        axes[intent] = AxisState(value=value, active=active)
                    else:
                        # max по модулю, active по OR
                        if abs(value) > abs(prev_state.value):
                            new_value = value
                        else:
                            new_value = prev_state.value
                        axes[intent] = AxisState(
                            value=new_value,
                            active=prev_state.active or active,
                        )

        return InputState(axes=axes)