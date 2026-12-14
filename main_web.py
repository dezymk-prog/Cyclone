from browser import window, document, aio
import json
from uplog.log_level import LogLevel
from game.web.web_logger import WebLogger

from loaders.asset_manager import AssetManager
from game.map.test_map import build_test_map
from game.logic.game_config import GameConfig
from game.logic.game_state import GameState, Helicopter
from game.logic.game_logic import GameLogic
from game.input.input_config import default_game_input_config, default_menu_input_config
from game.input.input_state_builder import InputStateBuilder
from game.input.gameplay_input_mapper import GameplayInputMapper
from game.logic.game_scene_manager import GameSceneManager
from game.logic.scenes.main_menu_scene import MainMenuScene
from game.logic.scenes.loading_gameplay_scene import LoadingGameplayScene
from game.logic.scenes.gameplay_scene import GameplayScene
from game.logic.scenes.loading_results_scene import LoadingResultsScene
from game.logic.scenes.results_scene import ResultsScene
from game.web.web_input_source import WebInputSource
from game.web.babylon_physics import BabylonPhysics
from game.web.babylon_output import BabylonOutput
from game.web.babylon_asset_loader import BabylonAssetLoader
from game.web.camera_controller import WebCameraController
from game.contracts.physics_report import PhysicsReport


BABYLON = window.BABYLON
# SCENARIO_URL = "assets/scenario/main_scenario.json"
SCENARIO_URL = "assets/scenario/debug_scenario.json"


def hide_loading_overlay() -> None:
    overlay = document.getElementById("loading-overlay")
    if overlay is not None:
        overlay.style.display = "none"


def show_error_on_overlay(message: str) -> None:
    overlay = document.getElementById("loading-overlay")
    if overlay is not None:
        overlay.innerHTML = (
            f'<div style="color:#fff;font-family:monospace;'
            f'font-size:18px;text-align:center;">{message}</div>'
        )


async def load_scenario(url: str) -> dict:
    req = await aio.get(url, format="text")
    return json.loads(req.data)


def _build_assets(scene, assets_data: list[dict]) -> dict:
    """Создать IAssetLoader для каждого ресурса из сценария."""
    loaders = {}
    for item in assets_data:
        path = item["path"]
        # пока только модели .glb; для других типов — другие загрузчики
        loaders[path] = BabylonAssetLoader(
            scene, "", "assets/models/helicopter/", "base_model.glb"
        )
    return loaders


def _build_scenes(scenario, state, logic, physics, camera_controller,
                  gameplay_mapper, last_report, asset_manager, output) -> dict:
    scenes = {}
    for name, data in scenario["scenes"].items():
        if name == "main_menu":
            scenes[name] = MainMenuScene(
                items=data.get("items", []),
                title=data.get("title", "Меню"),
            )
        elif name == "loading_gameplay":
            assets = _build_assets(output.scene, data.get("assets", []))
            scenes[name] = LoadingGameplayScene(
                asset_manager=asset_manager,
                assets=assets,
                duration=data.get("duration", 1.5),
                title=data.get("title", "Загрузка..."),
            )
        elif name == "gameplay":
            scenes[name] = GameplayScene(
                state=state, logic=logic, physics=physics,
                camera_controller=camera_controller,
                mapper=gameplay_mapper, start_report=last_report,
                asset_manager=asset_manager, output=output,
            )
        elif name == "loading_results":
            scenes[name] = LoadingResultsScene(
                duration=data.get("duration", 0.8),
                title=data.get("title", "Обработка..."),
            )
        elif name == "results":
            scenes[name] = ResultsScene(state)
        else:
            raise ValueError(f"unknown scene name: {name}")
    return scenes


def start(scenario: dict) -> None:
    canvas = document["renderCanvas"]
    canvas.focus()
    canvas.bind("click", lambda ev: canvas.focus())
    engine = BABYLON.Engine.new(canvas, True)
    scene = BABYLON.Scene.new(engine)
    scene.clearColor = BABYLON.Color4.new(0.08, 0.10, 0.14, 1.0)

    light = BABYLON.HemisphericLight.new(
        "light", BABYLON.Vector3.new(0.5, 1, 0.2), scene
    )
    light.intensity = 1.1

    world_map = build_test_map()
    config = GameConfig()
    state = GameState(
        config=config,
        helicopter=Helicopter(hp=config.max_hp, fuel=config.max_fuel),
        storm_remaining=config.storm_duration,
    )
    logic = GameLogic(state, world_map)

    input_source = WebInputSource()
    state_builder = InputStateBuilder()
    gameplay_mapper = GameplayInputMapper()
    game_input_config = default_game_input_config()
    menu_input_config = default_menu_input_config()

    physics = BabylonPhysics(world_map, config.landing_gear, start_pos=(0.0, 0.0, 6.0))
    output = BabylonOutput(scene, state, world_map)
    camera_controller = WebCameraController(scene, canvas)

    asset_manager = AssetManager()

    last_report = PhysicsReport(
        position_3d=(0.0, 0.0, 6.0),
        velocity_3d=(0.0, 0.0, 0.0),
        rotation_3d=(0.0, 0.0, 0.0),
    )

    scenes = _build_scenes(
        scenario, state, logic, physics, camera_controller,
        gameplay_mapper, last_report, asset_manager, output,
    )
    scene_manager = GameSceneManager(scenes, scenario, asset_manager)

    def loop() -> None:
        dt = max(engine.getDeltaTime() / 1000.0, 1.0 / 120.0)
        input_state = state_builder.build(
            input_source, [game_input_config, menu_input_config]
        )
        scene_manager.update(input_state, dt)
        scene_manager.render(output, dt)
        scene.render()

    engine.runRenderLoop(loop)
    window.bind("resize", lambda ev: engine.resize())


async def main() -> None:
    logger = WebLogger(min_level=LogLevel.DEBUG)
    logger.uplog(LogLevel.INFO, "Starting")
    try:
        scenario = await load_scenario(SCENARIO_URL)
        hide_loading_overlay()
        start(scenario)
    except ValueError as e:
        print("scenario version error:", e)
        show_error_on_overlay(f"Ошибка сценария: {e}")
    except Exception as e:
        print("scenario load error:", e)
        show_error_on_overlay(f"Ошибка загрузки: {e}")


aio.run(main())