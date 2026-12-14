from browser import window

from uplog.log_level import LogLevel
from uplog.i_logger import ILogger


# Порядок уровней для фильтрации (чем больше — тем важнее)
_LEVEL_ORDER = {
    LogLevel.DEBUG: 0,
    LogLevel.INFO: 1,
    LogLevel.WARNING: 2,
    LogLevel.ERROR: 3,
}


class WebLogger(ILogger):
    """Веб-реализация: console.log (кроссплатформенно) + фильтр по уровню."""

    def __init__(self, min_level: LogLevel = LogLevel.DEBUG) -> None:
        self._min_level = min_level

    def uplog(self, level: LogLevel, message: str) -> None:
        if _LEVEL_ORDER[level] < _LEVEL_ORDER[self._min_level]:
            return
        prefix = level.name
        window.console.log(f"[{prefix}] {message}")
