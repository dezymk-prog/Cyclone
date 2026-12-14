from typing import Protocol

from .log_level import LogLevel


class ILogger(Protocol):
    """Единый интерфейс логирования. Не зависит от движка."""

    def uplog(self, level: LogLevel, message: str) -> None:
        """Записать сообщение с уровнем."""
        ...
