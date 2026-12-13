from typing import Any

from .asset_status import AssetStatus
from .i_asset_loader import IAssetLoader


class AssetManager:
    """Универсальный загрузчик набора ресурсов, сгруппированных по имени сцены."""

    def __init__(self, retry_delay: float = 1.0, max_retries: int = 3) -> None:
        self._retry_delay = retry_delay
        self._max_retries = max_retries

        self._queue: dict[str, dict[str, IAssetLoader]] = {}
        self._active: dict[str, dict[str, IAssetLoader]] = {}
        self._store: dict[str, dict[str, Any]] = {}
        self._retries: dict[str, dict[str, int]] = {}
        self._retry_timers: dict[str, dict[str, float]] = {}
        self._errors: dict[str, dict[str, str]] = {}

        self._status = AssetStatus.PENDING

    # ---------- задания ----------
    def load(self, group: str, loaders: dict[str, IAssetLoader]) -> None:
        """Добавить в _queue[group]. Уже загруженные (в _store[group]) — игнорируются.
        Для ресурсов в _queue/_active — сбрасывает попытки."""
        q = self._queue.setdefault(group, {})
        a = self._active.setdefault(group, {})
        store = self._store.get(group, {})
        retries = self._retries.setdefault(group, {})
        timers = self._retry_timers.setdefault(group, {})

        for path, loader in loaders.items():
            if path in store:
                continue
            if path in q or path in a:
                retries[path] = 0
                timers[path] = 0.0
                continue
            q[path] = loader
            retries[path] = 0
            timers[path] = 0.0

    def start(self) -> None:
        """_queue -> _active. Запустить download() для новых."""
        if not self._queue:
            if not self._active:
                self._status = AssetStatus.DONE
            return

        for group, loaders in self._queue.items():
            a = self._active.setdefault(group, {})
            for path, loader in loaders.items():
                a[path] = loader
                loader.download()
        self._queue = {}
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

        for group, loaders in list(self._active.items()):
            store = self._store.setdefault(group, {})
            retries = self._retries.setdefault(group, {})
            timers = self._retry_timers.setdefault(group, {})
            errors = self._errors.setdefault(group, {})

            for path in list(loaders.keys()):
                loader = loaders[path]
                st = loader.status()

                if st == AssetStatus.DONE:
                    store[path] = loader.result()
                    del loaders[path]
                    retries.pop(path, None)
                    timers.pop(path, None)
                    continue

                if st == AssetStatus.FAILED:
                    timers[path] = timers.get(path, 0.0) + dt
                    if timers[path] >= self._retry_delay:
                        timers[path] = 0.0
                        retries[path] = retries.get(path, 0) + 1
                        if retries[path] < self._max_retries:
                            loader.download()
                        else:
                            errors[path] = loader.error() or "unknown error"
                            any_failed = True
                            continue

                all_done = False

            if not loaders:
                self._active[group] = {}

        if any_failed:
            self._status = AssetStatus.FAILED
        elif all_done and not any(self._active.values()):
            self._status = AssetStatus.DONE
        else:
            self._status = AssetStatus.LOADING

    # ---------- состояние ----------
    def progress(self) -> float:
        if not self._active:
            return 1.0 if self._status == AssetStatus.DONE else 0.0
        total = 0.0
        count = 0
        for loaders in self._active.values():
            for loader in loaders.values():
                total += loader.progress()
                count += 1
        return total / count if count else 0.0

    def status(self) -> AssetStatus:
        return self._status

    def get(self, group: str, path: str) -> Any | None:
        if self._status != AssetStatus.DONE:
            return None
        return self._store.get(group, {}).get(path)

    def results(self, group: str) -> dict[str, Any] | None:
        if self._status != AssetStatus.DONE:
            return None
        return dict(self._store.get(group, {}))

    def error(self) -> str | None:
        if self._status != AssetStatus.FAILED:
            return None
        parts = []
        for group, errs in self._errors.items():
            for path, msg in errs.items():
                parts.append(f"{group}/{path}: {msg}")
        return "; ".join(parts) if parts else None

    # ---------- сброс ----------
    def clear(self, group: str, path: str) -> None:
        for d in (self._store, self._active, self._queue,
                  self._retries, self._retry_timers, self._errors):
            if group in d:
                d[group].pop(path, None)

    def clear_all(self) -> None:
        self._store = {}
        self._active = {}
        self._queue = {}
        self._retries = {}
        self._retry_timers = {}
        self._errors = {}
        self._status = AssetStatus.PENDING

    def flush(self, group: str) -> None:
        """Очистить группу во всех очередях (удаляет вложенный словарь)."""
        for d in (self._store, self._active, self._queue,
                  self._retries, self._retry_timers, self._errors):
            d.pop(group, None)