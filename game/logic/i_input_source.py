from typing import Protocol


class IInputSource(Protocol):
    """Источник физических сигналов ввода. Не знает про Intent."""

    def get_active_codes(self) -> set[str]:
        """Активные физические коды: 'keyw', 'mouse_button_0', 'touch_0', ..."""
        ...

    def get_axis_values(self) -> dict[str, float]:
        """Значения осей: {'x': 0.3, 'axis_2': -0.7, ...}"""
        ...

    def get_pointer_position(self) -> tuple[float, float]:
        """Нормализованные координаты указателя (0..1), или (-1, -1) если нет."""
        ...
