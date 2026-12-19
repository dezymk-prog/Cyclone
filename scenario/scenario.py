import json

from browser import aio
from uplog.log_level import LogLevel

from .scenario_version import adapt_scenario
from . import scenes as S
from . import transitions as T


class Scenario:
    """Объект «Сценарий»: загрузка, версионность, валидация, данные."""

    def __init__(self, logger) -> None:
        self._logger = logger
        self._initial: str | None = None
        self._scenes: dict = {}
        self._valid = False
        self._data: dict = {}

    # ---------- загрузка ----------
    async def load(self, url: str) -> None:
        req = await aio.get(url, format="text")
        data = json.loads(req.data)
        data = adapt_scenario(data)   # версионность (может поднять ValueError)
        self._data = data
        self._scenes = data.get("scenes", {})
        self._initial = data.get("initial")
        self._validate()
        self._valid = True

    # ---------- валидация ----------
    # ---------- валидация ----------
    def _validate(self) -> None:
        known_scenes = {v for k, v in vars(S).items() if k.startswith("SCENE_")}
        known_transitions = {
            v for k, v in vars(T).items() if k.startswith("TRANSITION_")
        }

        # 1. scenes обязательно, словарь, не пуст
        if not isinstance(self._scenes, dict) or not self._scenes:
            raise ValueError("scenario: 'scenes' missing, not a dict, or empty")

        # 2. initial: если нет — первый ключ scenes; если есть — должен быть в scenes
        if self._initial is None:
            self._initial = next(iter(self._scenes.keys()))
        elif self._initial not in self._scenes:
            raise ValueError(
                f"scenario: initial scene '{self._initial}' not in scenes"
            )

        # 3. выбранная сцена должна быть из scenes.py (иначе её не создать)
        if self._initial not in known_scenes:
            raise ValueError(
                f"scenario: initial scene '{self._initial}' not in scenes"
            )

        # 4. проверка всех сцен и всех переходов
        for name, scene_data in self._scenes.items():
            if name not in known_scenes:
                self._logger.uplog(
                    LogLevel.WARNING,
                    f"scenario: scene '{name}' not in scenes (ignored)",
                )
            if not isinstance(scene_data, dict):
                raise ValueError(f"scenario: scene '{name}' is not a dict")

            transitions = scene_data.get("transitions", {})
            if not isinstance(transitions, dict):
                raise ValueError(
                    f"scenario: scene '{name}' transitions is not a dict"
                )

            for event, to_scene in transitions.items():
                if event not in known_transitions:
                    raise ValueError(
                        f"scenario: transition event '{event}' in scene "
                        f"'{name}' not in transitions.py"
                    )
                if to_scene not in self._scenes:
                    raise ValueError(
                        f"scenario: transition '{name}' --{event}--> "
                        f"unknown scene '{to_scene}'"
                    )

            items = scene_data.get("items", [])
            if not isinstance(items, list):
                raise ValueError(
                    f"scenario: scene '{name}' items is not a list"
                )
            for item in items:
                if not isinstance(item, dict):
                    raise ValueError(
                        f"scenario: scene '{name}' item is not a dict"
                    )
                event = item.get("event")
                if event is not None and event not in known_transitions:
                    raise ValueError(
                        f"scenario: item event '{event}' in scene '{name}' "
                        f"not in transitions.py"
                    )

    # ---------- данные ----------
    @property
    def initial(self) -> str | None:
        return self._initial

    @property
    def scenes(self) -> dict:
        return self._scenes

    def transitions(self, scene_name: str) -> dict:
        return self._scenes.get(scene_name, {}).get("transitions", {})

    def is_valid(self) -> bool:
        return self._valid