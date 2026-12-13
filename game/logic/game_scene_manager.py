from ..contracts.input_state import InputState
from ..output.i_output_adapter import IOutputAdapter
from .scenario_version import adapt_scenario


class GameSceneManager:
    """Арбитр: знает сцены и сценарий переходов, переключает сцены по событиям."""

    def __init__(self, scenes: dict, scenario: dict, asset_manager) -> None:
        self.scenes = scenes
        self.scenario = adapt_scenario(scenario)
        self.asset_manager = asset_manager
        self.current = self.scenario["initial"]
        self._validate()
        self.scenes[self.current].enter()

    def _validate(self) -> None:
        initial = self.scenario.get("initial")
        if initial is None:
            raise ValueError("scenario: missing 'initial'")
        if initial not in self.scenes:
            raise ValueError(f"scenario: initial scene '{initial}' not in scenes")

        scenes_data = self.scenario.get("scenes", {})
        for name, data in scenes_data.items():
            if name not in self.scenes:
                raise ValueError(f"scenario: scene '{name}' not in scenes")
            for event, to_scene in data.get("transitions", {}).items():
                if to_scene not in self.scenes:
                    raise ValueError(
                        f"scenario: transition '{name}' --{event}--> "
                        f"unknown scene '{to_scene}'"
                    )

    def update(self, input_state: InputState, dt: float) -> None:
        scene = self.scenes[self.current]
        event = scene.update(input_state, dt)
        if event is None:
            return
        scene_data = self.scenario.get("scenes", {}).get(self.current, {})
        transitions = scene_data.get("transitions", {})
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
        prev = self.current
        self.scenes[prev].exit()
        self.current = scene
        self.scenes[scene].enter()
        self.asset_manager.flush(prev)
