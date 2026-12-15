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
        self._initial = data.get("initial")
        self._scenes = data.get("scenes", {})
        self._validate()
        self._valid = True

    # ---------- валидация ----------
    def _validate(self) -> None:
        known_scenes = set(S.__dict__.values())
        known_transitions = set(T.__dict__.values())

        if self._initial is None:
            self._logger.uplog(LogLevel.ERROR, "scenario: missing 'initial'")
        elif self._initial not in known_scenes:
            self._logger.uplog(
                LogLevel.WARNING,
                f"scenario: initial scene '{self._initial}' not in scenes.py",
            )

        for name, scene_data in self._scenes.items():
            if name not in known_scenes:
                self._logger.uplog(
                    LogLevel.WARNING,
                    f"scenario: scene '{name}' not in scenes.py",
                )
            transitions = scene_data.get("transitions", {})
            for event, to_scene in transitions.items():
                if event not in known_transitions:
                    self._logger.uplog(
                        LogLevel.WARNING,
                        f"scenario: transition '{name}' --{event}--> "
                        f"event '{event}' not in transitions.py",
                    )
                if to_scene not in known_scenes:
                    self._logger.uplog(
                        LogLevel.WARNING,
                        f"scenario: transition '{name}' --{event}--> "
                        f"unknown scene '{to_scene}'",
                    )
            for item in scene_data.get("items", []):
                event = item.get("event")
                if event is not None and event not in known_transitions:
                    self._logger.uplog(
                        LogLevel.WARNING,
                        f"scenario: item event '{event}' in scene '{name}' "
                        f"not in transitions.py",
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
