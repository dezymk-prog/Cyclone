from typing import Any

from .asset_status import AssetStatus
from .i_asset_loader import IAssetLoader


class AssetManager:
    """Универсальный загрузчик набора ресурсов. Не знает ни про движок, ни про игру.

    - load(loaders): добавить в очередь (план следующего start()).
    - start(): запустить то, что в очереди.
    - update(dt): опросить активные загрузчики, повторить неудачные.
    - status(): PENDING / LOADING / DONE / FAILED.
    - get(key): ресурс из _store (только при DONE), иначе None.
    - results(): копия _store (только при DONE), иначе None.
    - error(): строка «ключ: причина; ...» при FAILED, иначе None.
    - clear(key) / clear_all(): удалить из _store, _active, _queue.
    """

    def __init__(self, retry_delay: float = 1.0, max_retries: int = 3) -> None:
        self._retry_delay = retry_delay
        self._max_retries = max_retries

        self._queue: dict[str, IAssetLoader] = {}
        self._active: dict[str, IAssetLoader] = {}
        self._store: dict[str, Any] = {}

        self._retries: dict[str, int] = {}
        self._retry_timers: dict[str, float] = {}
        self._errors: dict[str, str] = {}

        self._status = AssetStatus.PENDING

    # ---------- задания ----------
    def load(self, loaders: dict[str, IAssetLoader]) -> None:
        """Добавить в очередь. Если ключ уже в _store — не добавляет."""
        for key, loader in loaders.items():
            if key in self._store:
                continue
            self._queue[key] = loader

    def start(self) -> None:
        """Запустить всё из очереди. _active дополняется, _queue очищается."""
        if not self._queue:
            if not self._active:
                self._status = AssetStatus.DONE
            return

        for key, loader in self._queue.items():
            self._active[key] = loader
            self._retries[key] = 0
            self._retry_timers[key] = 0.0
            loader.download()

        self._queue.clear()
        self._status = AssetStatus.LOADING

    # ---------- обновление ----------
    def update(self, dt: float) -> None:
        if self._status in (AssetStatus.DONE, AssetStatus.FAILED):
            return
        if not self._active:
            self._status = AssetStatus.DONE
            return

        all_done = True
        any_failed = False

        for key in list(self._active.keys()):
            loader = self._active[key]
            st = loader.status()

            if st == AssetStatus.DONE:
                self._store[key] = loader.result()
                del self._active[key]
                self._retries.pop(key, None)
                self._retry_timers.pop(key, None)
                continue

            if st == AssetStatus.FAILED:
                self._retry_timers[key] = self._retry_timers.get(key, 0.0) + dt
                if self._retry_timers[key] >= self._retry_delay:
                    self._retry_timers[key] = 0.0
                    self._retries[key] = self._retries.get(key, 0) + 1
                    if self._retries[key] < self._max_retries:
                        loader.download()   # повтор
                    else:
                        self._errors[key] = loader.error() or "unknown error"
                        any_failed = True
                        continue

            # ещё грузится или ждёт повтора
            all_done = False

        if any_failed:
            self._status = AssetStatus.FAILED
        elif all_done and not self._active:
            self._status = AssetStatus.DONE
        else:
            self._status = AssetStatus.LOADING

    # ---------- состояние ----------
    def progress(self) -> float:
        if not self._active:
            return 1.0 if self._status == AssetStatus.DONE else 0.0
        total = sum(l.progress() for l in self._active.values())
        return total / len(self._active)

    def status(self) -> AssetStatus:
        return self._status

    def get(self, key: str) -> Any | None:
        if self._status != AssetStatus.DONE:
            return None
        return self._store.get(key)

    def results(self) -> dict[str, Any] | None:
        if self._status != AssetStatus.DONE:
            return None
        return dict(self._store)

    def error(self) -> str | None:
        if self._status != AssetStatus.FAILED or not self._errors:
            return None
        parts = [f"{k}: {v}" for k, v in self._errors.items()]
        return "; ".join(parts)

    # ---------- сброс ----------
    def clear(self, key: str) -> None:
        self._store.pop(key, None)
        self._active.pop(key, None)
        self._queue.pop(key, None)
        self._retries.pop(key, None)
        self._retry_timers.pop(key, None)
        self._errors.pop(key, None)

    def clear_all(self) -> None:
        self._store.clear()
        self._active.clear()
        self._queue.clear()
        self._retries.clear()
        self._retry_timers.clear()
        self._errors.clear()
        self._status = AssetStatus.PENDING
