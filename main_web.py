from browser import window, document, html

from game.map.test_map import build_test_map
from game.logic.game_config import GameConfig
from game.logic.game_state import GameState, Helicopter, GameOutcome
from game.logic.game_logic import GameLogic
from game.web.web_input_source import WebInputSource
from game.web.babylon_physics import BabylonPhysics
from game.web.babylon_output import BabylonOutput
from game.logic.physics_report import PhysicsReport
from game.logic.input_config import default_input_config


BABYLON = window.BABYLON


def start() -> None:
    canvas = document["renderCanvas"]
    canvas.focus()  # сразу даём фокус
    canvas.bind("click", lambda ev: canvas.focus())  # и при клике тоже
    engine = BABYLON.Engine.new(canvas, True)
    scene = BABYLON.Scene.new(engine)
    scene.clearColor = BABYLON.Color4.new(0.08, 0.10, 0.14, 1.0)

    # Камера сверху-сбоку
    #camera = BABYLON.ArcRotateCamera.new(
    #   "cam", -1.2, 1.1, 60.0,
    #    BABYLON.Vector3.new(0, 2, 0), scene,
    #)
    #camera.attachControl(canvas, True)
    camera = BABYLON.FreeCamera.new(
        "cam", BABYLON.Vector3.new(0, 20, -40), scene
    )
    camera.setTarget(BABYLON.Vector3.new(0, 2, 0))
    camera.attachControl(canvas, True)

    light = BABYLON.HemisphericLight.new(
        "light", BABYLON.Vector3.new(0.5, 1, 0.2), scene
    )
    light.intensity = 1.1

    # Карта и состояние
    world_map = build_test_map()
    config = GameConfig()
    state = GameState(
        config=config,
        helicopter=Helicopter(hp=config.max_hp, fuel=config.max_fuel),
        storm_remaining=config.storm_duration,
    )
    logic = GameLogic(state, world_map)

    # Адаптеры
    input_source = WebInputSource(default_input_config())
    physics = BabylonPhysics(world_map, config.landing_gear, start_pos=(0.0, 0.0, 6.0))
    output = BabylonOutput(scene, state, world_map)

    # HUD
    hud_div = html.DIV(id="hud")
    document.body <= hud_div
    hud_div.style = (
        "position:absolute;top:10px;left:10px;color:#fff;"
        "font-family:monospace;font-size:14px;z-index:10;"
        "background:rgba(0,0,0,0.4);padding:8px;border-radius:6px;"
    )

    last_report = PhysicsReport(
        position_3d=(0.0, 0.0, 6.0),
        velocity_3d=(0.0, 0.0, 0.0),
        rotation_3d=(0.0, 0.0, 0.0),
    )

    def loop() -> None:
        nonlocal last_report
        dt = max(engine.getDeltaTime() / 1000.0, 1.0 / 120.0)

        frame = input_source.read_frame()
        # print("frame:", frame.forward, frame.strafe, frame.vertical)
        intent = logic.tick(frame, last_report, dt)
        last_report = physics.step(intent, dt)
        output.sync(last_report)

        hud = output.hud(last_report)
        # hud_div.text = (
        #         f"HP: {hud['hp']}  Fuel: {hud['fuel']}  Slots: {hud['slots_free']}  "
        #         f"Storm: {hud['storm']}s  Outcome: {hud['outcome']}\n"
        #         f"pos=({hud['pos_x']},{hud['pos_y']})  yaw={hud['yaw']}  "
        #         f"alt={hud['altitude']}  vz={hud['vz']}  "
        #         f"landed={hud['landed']}  ground={hud['ground']}"
        #         + (f"\n({hud['reason']})" if hud['reason'] else "")
        # )
        hud_div.text = (
                f"HP: {hud['hp']}  Fuel: {hud['fuel']}  Slots: {hud['slots_free']}  "
                f"Storm: {hud['storm']}s  Outcome: {hud['outcome']} "
                f"pos=({hud['pos_x']},{hud['pos_y']})  yaw={hud['yaw']}  "
                f"alt={hud['altitude']}  vz={hud['vz']}  "
                f"landed={hud['landed']}  ground={hud['ground']}  "
                + (f"({hud['reason']})" if hud['reason'] else "NoReason")
        )
        scene.render()

    engine.runRenderLoop(loop)
    window.bind("resize", lambda ev: engine.resize())


start()

