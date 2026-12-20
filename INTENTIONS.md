# План намерений

Здесь собрано то, что отложено «на потом», но не забыто. Формат:
каждый пункт — что сделать, зачем, и (если есть) где в коде.

Устойчивые договорённости (принципы) — в `ARCHITECTURE.md`.
Этот файл — только задачи.

---

## Управление и ввод

- [ ] **Pointer lock для мыши (3D).**
  Причина: мышь должна задавать `target_yaw` в геймплее.
  Где: `WebInputSource`, `GameplayInputMapper`, `PhysicsIntent` (`target_yaw`).

- [ ] **Мышь/тач как `target_yaw` в 3D.**
  Причина: сейчас мышь даёт оси `x`/`y`, но не используется для `yaw`.
  Где: `default_game_input_config()` (`YAW_LEFT`/`YAW_RIGHT` к `mouse_axis`),
  `PhysicsIntent` (`target_yaw`).

- [ ] **Мультитач.**
  Причина: сейчас только `touch_0`.
  Где: `WebInputSource`, `InputStateBuilder`.

- [ ] **Геймпад.**
  Причина: `gamepad_button_0`/`gamepad_axis_N` в `InputConfig`, но
  `WebInputSource` не читает геймпад.
  Где: `WebInputSource` (`navigator.getGamepads()`), `default_game_input_config()`.

- [ ] **Управление с сенсорного экрана (тачскрин).**
  Причина: для геймплея нужны виртуальные джойстики/кнопки или жесты.
  Где: `WebInputSource` (тач), `InputConfig`, `BabylonOutput` (отрисовка),
  `InputStateBuilder`.

- [ ] **Экран настроек (`SettingsScene`).**
  Причина: переназначение игровых клавиш, `localStorage`.
  Где: `game/logic/scenes/settings_scene.py`, `InputConfig`.

- [ ] **Активность пункта меню (не в сценарии).**
  Причина: «Продолжить игру» неактивен, если нет сохранения. `active` — в коде,
  не в JSON.
  Где: `MainMenuScene` (чтение `active`), сохранение/состояние.

---

## HUD и вывод

- [ ] **`draw_text` — `align` уже добавлен.**
  Сделано: `align="left"|"center"|"right"` в `IOutputAdapter`/`BabylonOutput`,
  хак `x == 0.5` убран.

- [ ] **`draw_rect` — прижатие к правому краю.**
  Сделано: в HUD топливо прижато (`FUEL_BAR_X = 1.0 - margin - w`).

- [ ] **Графический HUD на Canvas.**
  Причина: временное решение — Babylon GUI (текст/полоски).
  Где: `GameplayScene._render_hud`, `BabylonOutput`.

- [ ] **HUD: полоска вертикальной скорости.**
  Причина: в концепте — полоска `vz`.
  Где: `GameplayScene._render_hud`.

- [ ] **HUD: компас, карта, индикатор слотов.**
  Причина: в концепте — компас, карта, слоты.
  Где: `GameplayScene._render_hud`, возможно `MapScene`.

- [ ] **Panda3D-вывод (`PandaOutput`).**
  Причина: `IOutputAdapter` готов, `PandaOutput` не реализован.
  Где: `game/panda/panda_output.py`.

---

## Сценарий и сцены

- [ ] **Сцены `continue_game`, `settings`, `quit` — заглушки в `_build_scenes`.**
  Причина: имена есть в `scenes.py`, валидатор пропустит их как `initial`/
  цель перехода, но в `_build_scenes` для них нет веток — `KeyError` в
  `GameSceneManager`.
  Где: `main_web.py` (`_build_scenes`), `game/logic/scenes/`.

- [ ] **`error_scene` в сценарии (опционально).**
  Причина: `SCENE_ERROR` — `ErrorScene` (код); можно добавить сцену в сценарий.
  Где: `debug_scenario.json`, `_build_scenes`.

- [ ] **`loading_failed` — сообщение игроку.**
  Причина: переход в `main_menu` есть, но сообщения нет.
  Где: `LoadingGameplayScene`, `main_web.py` (оверлей «Повторить»).

- [ ] **`items` у `gameplay` — пауза (Esc).**
  Причина: `items` и `transitions` есть в сценарии, но не используются.
  Где: `GameplayScene` (Esc → меню), `InputConfig` (`Intent.PAUSE`).

- [ ] **`VersionAdapter` — реализация.**
  Причина: пока заглушка, одна версия.
  Где: `scenario/scenario_version.py`.

- [ ] **`Scenario` — универсальность (Panda3D).**
  Причина: `Scenario.load` использует `aio` (веб). Для Panda3D — отдельный
  `Scenario` или абстрактная загрузка.
  Где: `scenario/scenario.py`.

- [ ] **`Scenario._validate` — `items ≥1`/`transitions ≥1` отменено.**
  Сделано: сцены загрузки без элементов управления — не ошибка.

---

## Геймплей и механики

- [ ] **Параметры геймплея в сценарий/ресурсы.**
  Сделано: `GameConfig` (`world.json`), `CameraConfig` (`world.json`),
  `HelicopterConfig`/`LandingGearConfig` (`params.json`), `start_pos` (сценарий).

- [ ] **Груз и лебёдка.**
  Причина: центральная механика концепта.
  Где: `GameState` (`Equipment`), `GameLogic`, `BabylonPhysics`, `BabylonOutput`.

- [ ] **Учёные и погрузка/выгрузка.**
  Причина: вторая половина механики.
  Где: `GameState` (`Scientist`), `GameLogic`, `BabylonOutput`.

- [ ] **Зоны ветра и шторм.**
  Причина: в концепте — зоны усиления ветра.
  Где: `WorldMap` (`WindZone`), `GameLogic`, `BabylonOutput`.
  Закладка: `_disturb(heli, duration)` + `control_disturbed`/
  `control_disturbed_remaining` (временное воздействие, не `FALLING`).

- [ ] **Здание эвакуации и зона выгрузки.**
  Причина: доставка груза засчитывается в здании.
  Где: `WorldMap`, `GameLogic`, `BabylonOutput`.

- [ ] **Заправка и ремонт на площадках.**
  Причина: в концепте — заправка/ремонт.
  Где: `GameLogic`, `GameConfig`.

- [ ] **Победа/поражение: полные условия.**
  Причина: сейчас `LOSE` по крушению (`_crash`); победа — позже.
  Где: `GameLogic`, `Player.round_state`.

- [ ] **Сброс `scientists`/`equipment` в `GameplayScene.enter()`.**
  Сделано: `.clear()` в `enter()`.

- [ ] **`camera_controller.reset()`.**
  Сделано: `WebCameraController.reset()`; вызывается в `GameplayScene.enter()`.

- [ ] **Камера: режим `WINCH`.**
  Причина: камера за крюком лебёдки.
  Где: `CameraMode.WINCH`, `WebCameraController.update`, физика лебёдки.

- [ ] **`events` в `BabylonPhysics`.**
  Причина: контакты/груз не генерируются, `PhysicsReport.events` пуст.
  Где: `BabylonPhysics`, `GameLogic._apply_report`.

- [ ] **`_fail`/`_disturb`/`_crash` — вызовы.**
  Причина: `_disturb` пока никем не вызывается (ветер не реализован);
  `control_disturbed` не влияет на физику/управление.
  Где: `GameLogic`, `BabylonPhysics`, `_make_intent`.

---

## Архитектура и инфраструктура

- [ ] **`PandaInputSource` и `PandaPhysics`.**
  Причина: `panda/` — заглушки.
  Где: `game/panda/panda_input_source.py`, `game/panda/panda_physics.py`.

- [ ] **`README.md` — описание проекта.**
  Причина: пустой/минимальный.
  Где: `README.md`.

- [ ] **Тесты логики без движка.**
  Причина: `GameLogic`, `WorldMap`, `InputStateBuilder` — чистый Python.
  Где: `tests/`.

- [ ] **Сохранение/загрузка.**
  Причина: прогресс игрока, настройки.
  Где: `localStorage` (веб), файл (Panda3D).

- [ ] **`AssetManager` — логирование.**
  Причина: `logger` передан, но `AssetManager` пока не логирует `FAILED`/`retry`.
  Где: `loaders/asset_manager.py`.

- [ ] **`GameConfig`/`CameraConfig` — `world.json` секция `camera`.**
  Сделано: `CameraConfig` отдельно от `GameConfig`, `ConfigDefault`.

- [ ] **`JsonAssetLoader`.**
  Сделано: `loaders/json_asset_loader.py` (JSON через `aio.get` + `json.loads`).

- [ ] **`error.html`.**
  Сделано: готовая страница с сообщением (`sessionStorage`/`?msg=`) и
  кнопкой «Перезагрузить»; переход из `main_web.py` при ошибке сценария.

---

## Мультиплеер (закладки)

- [ ] **Сервер/сеть.**
  Причина: клиент-серверная игра (MMORPG-подобная) — позже. Сейчас — синглплеер
  с закладками.

- [ ] **Список вертолётов от сервера.**
  Причина: `loading_gameplay.helicopters` — закладка на список моделей всех
  вертолётов.
  Где: `Scenario`, `_build_loaders`, `LoadingGameplayScene`.

- [ ] **`local_id` от сервера.**
  Причина: сейчас `"local"`.
  Где: `GameState.local_id`, `Player`.

- [ ] **`RoundState` на игрока.**
  Причина: у каждого игрока свой `RoundState`; раунд для игрока не
  заканчивается сразу по крушению вертолёта, а по окончанию раунда.
  Где: `Player.round_state`, `GameLogic._crash`, `GameplayScene`.

- [ ] **Камера/ввод по игрокам.**
  Причина: один клиент = один вертолёт; разведение по `id`/игрокам.
  Где: `GameplayScene`, `WebCameraController`, `InputState`.

- [ ] **Синхронизация состояния.**
  Причина: сервер авторитетен, клиент шлёт интенты своего вертолёта.
  Где: контракты `PhysicsIntent`/`PhysicsReport` (один вертолёт — пакет).

---

## Мелочи

- [ ] **`world_map.py`:** дубликат `water_level_at` — убрать.
- [ ] **`show_error_on_overlay`:** убран (заменён `error.html`).
- [ ] **`_hit_test` в `MainMenuScene`:** добавлен `px` — сделано.
- [ ] **`ResultsScene` на `items`** — сделано.
- [ ] **`MenuInputMapper.is_active` → `active`** — сделано.
- [ ] **`_crash` → `CRASHED` + `OUT_OF_FUEL`/`STORM_PEAK` → `FailureState`** — сделано.
- [ ] **`callable` → `Callable`** — не сделано.
- [ ] **`config/` в дереве, комментарий `game/logic/input_config.py`** — не сделано.
- [ ] **`TRANSITION_CONTINUE_SELECTED` в `results_scene.py`** — не используется
  (событие из `items`) — можно убрать импорт.
- [ ] **`_KNOWN_SCENES` и `_build_scenes`: `continue_game`/`settings`/`quit`** —
  нет веток (см. выше).