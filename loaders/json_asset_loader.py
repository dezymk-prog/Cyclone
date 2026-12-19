import json

from browser import aio

from loaders.asset_status import AssetStatus
from loaders.i_asset_loader import IAssetLoader


class JsonAssetLoader(IAssetLoader):
    """Загружает один JSON-ресурс (params.json, world.json и т.п.) через aio.get."""

    def __init__(self, url: str) -> None:
        self._url = url
        self._status = AssetStatus.PENDING
        self._progress = 0.0
        self._result = None
        self._error: str | None = None

    # ---------- IAssetLoader ----------
    def download(self) -> None:
        self._status = AssetStatus.LOADING
        self._progress = 0.0
        self._result = None
        self._error = None
        self._task = aio.run(self._download_async())

    async def _download_async(self) -> None:
        try:
            req = await aio.get(self._url, format="text")
            data = json.loads(req.data)
            self._result = data
            self._progress = 1.0
            self._status = AssetStatus.DONE
        except Exception as e:
            self._error = str(e)
            self._progress = 0.0
            self._status = AssetStatus.FAILED

    def progress(self) -> float:
        return self._progress

    def status(self) -> AssetStatus:
        return self._status

    def result(self):
        return self._result

    def error(self) -> str | None:
        return self._error
