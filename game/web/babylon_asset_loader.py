from browser import window

from loaders.asset_status import AssetStatus
from loaders.i_asset_loader import IAssetLoader


BABYLON = window.BABYLON


class BabylonAssetLoader(IAssetLoader):
    """Загружает один ресурс (модель .glb) через Babylon SceneLoader.

    Использует window.loadModel (обёртка в index.html), потому что
    SceneLoader.ImportMeshAsync из Brython может терять `this`.
    """

    def __init__(
        self,
        scene,
        obj_name: str,
        root_url: str,
        file_name: str,
    ) -> None:
        self._scene = scene
        self._obj_name = obj_name
        self._root_url = root_url
        self._file_name = file_name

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

        promise = window.loadModel(
            self._scene, self._obj_name, self._root_url, self._file_name
        )
        promise.then(self._on_success).catch(self._on_error)

    def progress(self) -> float:
        return self._progress

    def status(self) -> AssetStatus:
        return self._status

    def result(self):
        return self._result

    def error(self) -> str | None:
        return self._error

    # ---------- колбэки ----------
    def _on_success(self, result) -> None:
        # result.meshes — список мешей; берём корневой узел.
        # Для одного объекта (obj_name) — meshes[0].
        self._result = result.meshes[0] if result.meshes else None
        self._progress = 1.0
        self._status = AssetStatus.DONE

    def _on_error(self, err) -> None:
        self._error = str(err) if err is not None else "unknown error"
        self._progress = 0.0
        self._status = AssetStatus.FAILED
