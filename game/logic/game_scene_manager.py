from ..contracts.input_state import InputState
from ..output.i_output_adapter import IOutputAdapter
from scenario.scenario import Scenario
from scenario.scenes import SCENE_ERROR
from uplog.log_level import LogLevel


class GameSceneManager:
    """Арбитр: знает сцены и сценарий переходов, переключает сцены по событиям."""

    def __init__(self, scenes: dict, scenario: Scenario, asset_manager, logger) -> None:
        self.scenes = scenes
        self.scenario = scenario
        self.asset_manager = asset_manager
        self._logger = logger
        self.current = scenario.initial
        self.scenes[self.current].enter()

    def update(self, input_state: InputState, dt: float) -> None:
        scene = self.scenes[self.current]
        event = scene.update(input_state, dt)
        if event is None:
            return
        transitions = self.scenario.transitions(self.current)
        next_scene = transitions.get(event)
        if next_scene is None:
            self._logger.uplog(
                LogLevel.WARNING,
                f"unknown transition '{event}' in scene '{self.current}'",
            )
            self._switch_to_error()
            return
        if next_scene not in self.scenes:
            self._logger.uplog(
                LogLevel.WARNING,
                f"transition to unknown scene '{next_scene}' "
                f"from '{self.current}'",
            )
            self._switch_to_error()
            return
        self._switch_to(next_scene)

    def render(self, output: IOutputAdapter, dt: float) -> None:
        self.scenes[self.current].render(output, dt)

    def _switch_to(self, scene: str) -> None:
        prev = self.current
        self.scenes[prev].exit()
        self.current = scene
        self.scenes[scene].enter()
        self.asset_manager.flush(prev)

    def _switch_to_error(self) -> None:
        if SCENE_ERROR in self.scenes:
            self._switch_to(SCENE_ERROR)
        else:
            self._logger.uplog(
                LogLevel.ERROR,
                "game_scene_manager: error scene is missing, staying in current",
            )
