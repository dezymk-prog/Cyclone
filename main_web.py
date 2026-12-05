from browser import window, document, html

from game.map.test_map import build_test_map
from game.logic.game_config import GameConfig
from game.logic.game_state import GameState, Helicopter, GameOutcome
from game.logic.game_logic import GameLogic
from game.logic.input_config import default_game_input_config, default_menu_input_config
from game.logic.input_state_builder import InputStateBuilder
from game.logic.gameplay_input_mapper import GameplayInputMapper
from game.logic.game_scene_manager import GameSceneManager
from game.logic.scenes.main_menu_scene import MainMenuScene
from game.logic.scenes.results_scene import ResultsScene
from game.web.web_input_source import WebInputSource
from game.web.babylon_physics import BabylonPhysics
from game.web.babylon_output import BabylonOutput
from game.web.camera_controller import WebCameraController
from game.logic.physics_report import PhysicsReport


BABYLON = window.BABYLON


# --- Временный сценарий (пока не обсуждали формат файла) ---
TEMP_SCENARIO = {
    "initial": "main_menu",
    "transitions": {
        "main_menu": {
            "play_selected": "results",          # временно: сразу в результаты
            "settings_selected": "main_menu",    # заглушка
            "quit_selected": "main_menu",        # заглушка
        },
        "results": {
            "continue_selected": "main_menu",
        },
    },
}


def start() -> None:
    canvas = document["renderCanvas"]
    canvas.focus()
    canvas.bind("click", lambda ev: canvas.focus())
    engine = BABYLON.Engine.new(canvas, True)
    # engine.renderEvenInBackground = True
    scene = BABYLON.Scene.new(engine)
    scene.clearColor = BABYLON.Color4.new(0.08, 0.10, 0.14, 1.0)

    light = BABYLON.HemisphericLight.new(
        "light", BABYLON.Vector3.new(0.5, 1, 0.2), scene
    )
    light.intensity = 1.1

    # Карта и состояние (нужны для GameplayScene и ResultsScene)
    world_map = build_test_map()
    config = GameConfig()
    state = GameState(
        config=config,
        helicopter=Helicopter(hp=config.max_hp, fuel=config.max_fuel),
        storm_remaining=config.storm_duration,
    )
    logic = GameLogic(state, world_map)

    # Ввод: источник + builder + мапперы + конфиги
    input_source = WebInputSource()
    state_builder = InputStateBuilder()
    gameplay_mapper = GameplayInputMapper()
    game_input_config = default_game_input_config()
    menu_input_config = default_menu_input_config()

    # Физика, вывод, камера
    physics = BabylonPhysics(world_map, config.landing_gear, start_pos=(0.0, 0.0, 6.0))
    output = BabylonOutput(scene, state, world_map)
    camera_controller = WebCameraController(scene, canvas)

    # Сцены (пока только меню и результаты)
    menu_scene = MainMenuScene(
        items=["Играть", "Настройки", "Выход"],
        title="Эвакуация",
    )
    results_scene = ResultsScene(state)

    scenes = {
        "main_menu": menu_scene,
        "results": results_scene,
    }

    scene_manager = GameSceneManager(scenes, TEMP_SCENARIO)

    last_report = PhysicsReport(
        position_3d=(0.0, 0.0, 6.0),
        velocity_3d=(0.0, 0.0, 0.0),
        rotation_3d=(0.0, 0.0, 0.0),
    )

    def loop() -> None:
        nonlocal last_report
        dt = max(engine.getDeltaTime() / 1000.0, 1.0 / 120.0)

        # Ввод: объединяем игровой и меню-конфиги
        input_state = state_builder.build(
            input_source, [game_input_config, menu_input_config]
        )

        # GameSceneManager: обновление и отрисовка текущей сцены
        scene_manager.update(input_state, dt)
        scene_manager.render(output, dt)

        scene.render()

    engine.runRenderLoop(loop)
    window.bind("resize", lambda ev: engine.resize())


start()
