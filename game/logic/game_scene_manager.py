from typing import Optional

from .input_state import InputState
from .i_output_adapter import IOutputAdapter


class GameSceneManager:
    """Арбитр: знает сцены и сценарий переходов, переключает сцены по событиям."""

    def __init__(self, scenes: dict, scenario: dict) -> None:
        self.scenes = scenes
        self.scenario = scenario
        self.current = scenario["initial"]
        self._validate()
        self.scenes[self.current].enter()

    def _validate(self) -> None:
        initial = self.scenario.get("initial")
        if initial is None:
            raise ValueError("scenario: missing 'initial'")
        if initial not in self.scenes:
            raise ValueError(f"scenario: initial scene '{initial}' not in scenes")
        transitions = self.scenario.get("transitions", {})
        for from_scene, events in transitions.items():
            if from_scene not in self.scenes:
                raise ValueError(f"scenario: transition from unknown scene '{from_scene}'")
            for event, to_scene in events.items():
                if to_scene not in self.scenes:
                    raise ValueError(
                        f"scenario: transition '{from_scene}' --{event}--> "
                        f"unknown scene '{to_scene}'"
                    )

    def update(self, input_state: InputState, dt: float) -> None:
        scene = self.scenes[self.current]
        event = scene.update(input_state, dt)
        if event is None:
            return
        transitions = self.scenario.get("transitions", {}).get(self.current, {})
        next_scene = transitions.get(event)
        if next_scene is None:
            print(
                f"[GameSceneManager] unknown event '{event}' "
                f"in scene '{self.current}'"
            )
            return
        self._switch_to(next_scene)

    def render(self, output: IOutputAdapter, dt: float) -> None:
        self.scenes[self.current].render(output, dt)

    def _switch_to(self, scene: str) -> None:
        self.scenes[self.current].exit()
        self.current = scene
        self.scenes[scene].enter()
