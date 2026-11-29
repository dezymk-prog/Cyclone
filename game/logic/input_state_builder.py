from .i_input_source import IInputSource
from .input_config import InputConfig
from .input_state import InputState
from .intent import Intent


class InputStateBuilder:
    """Применяет InputConfig к физическим сигналам источника."""

    def __init__(self) -> None:
        self._by_name = {i.name: i for i in Intent}

    def build(self, source: IInputSource, config: InputConfig) -> InputState:
        active_codes = source.get_active_codes()
        axis_values = source.get_axis_values()

        active: set[Intent] = set()
        axes: dict[Intent, float] = {}

        for intent_name, bindings in config.bindings.items():
            intent_enum = self._by_name.get(intent_name)
            if intent_enum is None:
                continue
            for b in bindings:
                if b.device == "key":
                    if b.code.lower() in active_codes:
                        active.add(intent_enum)
                elif b.device == "mouse_button" or b.device == "gamepad_button":
                    if b.code.lower() in active_codes:
                        active.add(intent_enum)
                elif b.device == "mouse_axis" or b.device == "gamepad_axis":
                    value = axis_values.get(b.code.lower(), 0.0) * b.sign
                    if abs(value) > 0.01:
                        axes[intent_enum] = axes.get(intent_enum, 0.0) + value

        return InputState(active=active, axes=axes)