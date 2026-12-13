from typing import Protocol, Any

from .asset_status import AssetStatus


class IAssetLoader(Protocol):
    """Загружает один ресурс. Не знает, что это за ресурс — для него это «ресурс»."""

    def download(self) -> None:
        """Начать загрузку. Повторный вызов сбрасывает состояние и начинает заново."""
        ...

    def progress(self) -> float:
        """Прогресс загрузки: 0.0 .. 1.0."""
        ...

    def status(self) -> AssetStatus:
        """Текущий статус: PENDING / LOADING / DONE / FAILED."""
        ...

    def result(self) -> Any | None:
        """Загруженный ресурс, если статус DONE. Иначе None."""
        ...

    def error(self) -> str | None:
        """Причина ошибки, если статус FAILED. Иначе None."""
        ...
