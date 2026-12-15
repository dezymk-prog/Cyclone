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

- [ ] **`draw_text` — убрать хак с `x == 0.5`.**
  Причина: сейчас выравнивание по `x == 0.5` (центр) или иначе (левый край).
  Где: `IOutputAdapter.draw_text` (добавить `align`), `BabylonOutput.draw_text`.

- [ ] **`draw_rect` — прижатие к правому краю.**
  Причина: `FUEL_BAR_X = 0.95`, правый край в `0.97 * width`.
  Где: `BabylonOutput.draw_rect`, `GameplayScene._render_hud`.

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

- [ ] **Сцены `continue_game`, `settings`, `quit`, `error_scene` — заглушки.**
  Причина: сценарий должен их содержать (обязательные сцены), код — реализации.
  Где: `game/logic/scenes/continue_game_scene.py`, `settings_scene.py`,
  `quit_scene.py`, `error_scene.py`; `_build_scenes`; `main_scenario.json`.

- [ ] **`unknown transition` → `SCENE_ERROR`.**
  Причина: при неизвестном переходе — отладочная сцена «Ошибка сценария»,
  а не «остаться».
  Где: `GameSceneManager.update` (уже есть `SCENE_ERROR`), `error_scene`.

- [ ] **Валидация/логирование полей сценария.**
  Причина: лишние/отсутствующие поля — логировать, не стопая игру.
  Где: `Scenario._validate` (частично есть), `_build_scenes`.

- [ ] **`assets` — разбор `path` в `BabylonAssetLoader`.**
  Причина: `_build_assets` — костыль с `root_url`/`file_name`.
  Где: `main_web.py` (`_build_assets`), `BabylonAssetLoader`.

- [ ] **`loading_failed` — сообщение игроку.**
  Причина: переход в `main_menu` есть, но сообщения нет.
  Где: `LoadingGameplayScene`, `main_web.py` (оверлей «Повторить»).

- [ ] **`items` у `gameplay` — пауза (Esc).**
  Причина: `items` и `transitions` есть в сценарии, но не используются.
  Где: `GameplayScene` (Esc → меню), `InputConfig` (`Intent.PAUSE`).

- [ ] **`results.items` — перевод на `items`.**
  Причина: `ResultsScene` использует `_hit_button`/`MENU_SELECT`.
  Где: `ResultsScene`.

- [ ] **`VersionAdapter` — реализация.**
  Причина: пока заглушка, одна версия.
  Где: `scenario/scenario_version.py`.

- [ ] **`Scenario` — универсальность (Panda3D).**
  Причина: `Scenario.load` использует `aio` (веб). Для Panda3D — отдельный
  `Scenario` или абстрактная загрузка.
  Где: `scenario/scenario.py`.

---

## Геймплей и механики

- [ ] **Параметры геймплея в сценарий.**
  Причина: `GameConfig`, `LandingGearConfig`, физика — захардкожены.
  Где: `game/logic/game_config.py`, `game/web/babylon_physics.py`,
  `main_scenario.json` (структура `config`).

- [ ] **Груз и лебёдка.**
  Причина: центральная механика концепта.
  Где: `GameState` (`Equipment`), `GameLogic`, `BabylonPhysics`, `BabylonOutput`.

- [ ] **Учёные и погрузка/выгрузка.**
  Причина: вторая половина механики.
  Где: `GameState` (`Scientist`), `GameLogic`, `BabylonOutput`.

- [ ] **Зоны ветра и шторм.**
  Причина: в концепте — зоны усиления ветра.
  Где: `WorldMap` (`WindZone`), `GameLogic`, `BabylonOutput`.

- [ ] **Здание эвакуации и зона выгрузки.**
  Причина: доставка груза засчитывается в здании.
  Где: `WorldMap`, `GameLogic`, `BabylonOutput`.

- [ ] **Заправка и ремонт на площадках.**
  Причина: в концепте — заправка/ремонт.
  Где: `GameLogic`, `GameConfig`.

- [ ] **Победа/поражение: полные условия.**
  Причина: сейчас только `CRASHED`/`OUT_OF_FUEL`/`STORM_PEAK_REACHED`.
  Где: `GameLogic`, `GameState`.

- [ ] **Сброс `scientists`/`equipment` в `GameplayScene.enter()`.**
  Причина: сейчас сбрасывается только вертолёт.
  Где: `GameplayScene.enter()`.

- [ ] **`camera_controller.reset()`.**
  Причина: нестабильный «чёрный экран» после «Выход → Играть».
  Где: `WebCameraController.reset()`, `GameplayScene.enter()`.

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

---

## Мелочи

- [ ] **`world_map.py`:** дубликат `water_level_at` — убрать.
- [ ] **`show_error_on_overlay`:** экранировать HTML в сообщении.
- [ ] **`_hit_test` в `MainMenuScene`:** добавить `px` (сейчас только `py`).
- [ ] **Убрать отладочные `print`** (если остались) — заменить на `logger.uplog`.
