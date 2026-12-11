# План намерений

Здесь собрано то, что отложено «на потом», но не забыто. Формат:
каждый пункт — что сделать, зачем, и (если есть) где в коде.

Устойчивые договорённости (принципы) — в `ARCHITECTURE.md`.
Этот файл — только задачи.

---

## Управление и ввод

- [ ] **Сменить `LAND` с `Ctrl` на `KeyC` (или `KeyX`).**
  Причина: `Ctrl+W` закрывает вкладку, `Ctrl+A` выделяет HUD.
  Где: `game/logic/input_config.py`, `default_game_input_config()`.

- [ ] **Модуль с именами сцен и событий.**
  Причина: сценарист должен знать допустимые имена (`"main_menu"`,
  `"play_selected"`, ...), чтобы не ошибаться. Модуль с константами
  и docstring для сценариста.
  Где: `game/logic/scene_names.py`, `game/logic/event_names.py`.

- [ ] **Pointer lock для мыши (3D).**
  Причина: мышь должна задавать `target_yaw` в геймплее, а не упираться в край экрана.
  Где: `WebInputSource`, `GameplayInputMapper`, `PhysicsIntent.target_vertical_speed` (аналогично для `target_yaw`).
  Детали: игрок задаёт целевой курс, вертолёт плавно доворачивается с ограниченной угловой скоростью (константа игры).

- [ ] **Мышь/тач как `target_yaw` в 3D.**
  Причина: сейчас мышь даёт оси `x`/`y`, но не используется в `GameplayInputMapper` для `yaw`.
  Где: `default_game_input_config()` (привязки `YAW_LEFT`/`YAW_RIGHT` к `mouse_axis`), `PhysicsIntent` (поле `target_yaw`).

- [ ] **Мультитач.**
  Причина: сейчас только `touch_0`. Позже — несколько касаний.
  Где: `WebInputSource`, `InputStateBuilder`.

- [ ] **Геймпад.**
  Причина: `gamepad_button_0`/`gamepad_axis_N` в `InputConfig`, но `WebInputSource` не читает геймпад.
  Где: `WebInputSource` (`navigator.getGamepads()`), `default_game_input_config()`.

- [ ] **Экран настроек (`SettingsScene`).**
  Причина: переназначение игровых клавиш, сохранение в `localStorage`.
  Где: `game/logic/scenes/settings_scene.py`, `InputConfig`, `default_game_input_config()`.

- [ ] **Валидация файла сценария (схема).**
  Причина: `GameSceneManager._validate` проверяет переходы, но не структуру (обязательные поля, `version`, `items`, события из `items` в `transitions`).
  Где: `game/logic/scenario_version.py` или отдельный `scenario_validator.py`.

---

## HUD и вывод

- [ ] **Вернуться на Babylon GUI для HUD/меню.**
  Причина: HTML/DOM даёт `Ctrl+A`-выделение текста, «выделенный» HUD.
  Где: `game/web/babylon_output.py` (`begin_2d`/`draw_*` через `AdvancedDynamicTexture`), обёртки в `index.html` (`CreateFullscreenUI`, `setGuiText` и т.д.).
  Детали: 2D-слой — `AdvancedDynamicTexture.CreateFullscreenUI`, `TextBlock`/`Rectangle`, обёртки для `_markAsDirty`.

- [ ] **Графический HUD на Canvas.**
  Причина: временное решение — HTML-полоски. Позже — Canvas или Babylon GUI с анимацией.
  Где: `GameplayScene._render_hud`, `BabylonOutput`.

- [ ] **HUD/меню на Babylon GUI — уточнение.**
  Причина: `AdvancedDynamicTexture.CreateFullscreenUI`, `TextBlock`/`Rectangle`.
  Обёртки: `createFullscreenUI`, `setGuiText`, `setGuiColor`, `setGuiFontSize`.
  Где: `game/web/babylon_output.py`, `index.html`.

- [ ] **HUD: полоска вертикальной скорости.**
  Причина: в концепте — полоска `vz`, растущая от высоты. Сейчас — только текст.
  Где: `GameplayScene._render_hud`.

- [ ] **HUD: компас, карта, индикатор слотов.**
  Причина: в концепте — компас, неподвижная карта, слоты.
  Где: `GameplayScene._render_hud`, возможно `MapScene`.

- [ ] **Panda3D-вывод (`PandaOutput`).**
  Причина: `IOutputAdapter` готов, но `PandaOutput` не реализован.
  Где: `game/panda/panda_output.py`.

---Lfkmit

## Геймплей и механики

- [ ] **Груз и лебёдка.**
  Причина: центральная механика концепта.
  Где: `GameState` (`Equipment`), `GameLogic` (`WINCH_LOWER`/`WINCH_RAISE`, `cargo_attach_request`), `BabylonPhysics` (груз как тело, constraint, `CargoWorldContact`, `HelicopterCargoContact`), `BabylonOutput` (визуализация груза и троса).

- [ ] **Учёные и погрузка/выгрузка.**
  Причина: вторая половина механики.
  Где: `GameState` (`Scientist`), `GameLogic` (посадка → `BOARDING` → `ON_BOARD`, выгрузка → `DELIVERED`), `BabylonOutput` (визуализация).

- [ ] **Зоны ветра и шторм.**
  Причина: в концепте — зоны усиления ветра, нарастающая сложность.
  Где: `WorldMap` (`WindZone`), `GameLogic` (HP в зоне, `control_disturbed`), `BabylonOutput` (карта).

- [ ] **Здание эвакуации и зона выгрузки.**
  Причина: в концепте — доставка груза засчитывается в здании.
  Где: `WorldMap` (`EvacuationBuildingData`), `GameLogic` (проверка «внутри полигона»), `BabylonOutput`.

- [ ] **Заправка и ремонт на площадках.**
  Причина: в концепте — заправка/ремонт на материке и архипелаге.
  Где: `GameLogic` (посадка → заправка/ремонт), `GameConfig` (скорости).

- [ ] **Победа/поражение: полные условия.**
  Причина: сейчас только `CRASHED`/`OUT_OF_FUEL`/`STORM_PEAK_REACHED`. Нужна `VICTORY` (все доставлены).
  Где: `GameLogic` (проверка всех `DELIVERED`), `GameState`.

- [ ] **Сброс `scientists`/`equipment` в `GameplayScene.enter()`.**
  Причина: сейчас сбрасывается только вертолёт/HP/топливо. Когда появятся учёные — сбрасывать их состояния.
  Где: `GameplayScene.enter()`.

- [ ] **`camera_controller.reset()`.**
  Причина: нестабильный «чёрный экран» после «Выход → Играть». Возможно, камера не сбрасывается.
  Где: `WebCameraController.reset()`, `GameplayScene.enter()`.

- [ ] **Загрузка модели вертолёта из Blender (`.glb`).**
  Причина: заменить процедурную пирамиду на реальную модель.
  Где: экспорт из Blender (`+Y Up`, `.glb`), `babylonjs.loaders.min.js`
  в `index.html`, `BabylonAssetLoader` для `.glb`,
  `BabylonOutput.set_helicopter_mesh(mesh)`.

- [ ] **`LoadingGameplayScene` с реальной загрузкой.**
  Причина: сейчас заглушка (фиктивный прогресс). Заменить на `AssetManager`.
  Где: `LoadingGameplayScene`, `AssetManager`, `main_web.py`.

- [ ] **`loading_failed` в сценарии.**
  Причина: при ошибке загрузки возврат в `main_menu`, а не в `gameplay`.
  Где: `main_scenario.json` (`transitions` для `loading_gameplay`:
  `"loading_failed": "main_menu"`).

- [ ] **Параметры геймплея в сценарий (уточнение).**
  Причина: `GameConfig`, `LandingGearConfig`, физика — захардкожены.
  Где: `game/logic/game_config.py`, `game/web/babylon_physics.py`,
  `main_scenario.json`.

- [ ] **Пауза в геймплее (Esc).**
  Причина: в сценарии у `gameplay` есть `items` (`Продолжить`, `Настройки`, `В меню`), но Esc не обрабатывается.
  Где: `GameplayScene` (Esc → показать меню), `InputConfig` (`Intent.PAUSE`).

- [ ] **`AssetManager` и `IAssetLoader`.**
  Причина: логика обсуждена (сценарий — «что» грузить, `AssetManager` —
  «как»), но код не написан.
  Где: `game/logic/asset_manager.py`, `game/logic/i_asset_loader.py`,
  `game/web/babylon_asset_loader.py`, `game/panda/panda_asset_loader.py`.

- [ ] **Валидация сценария (схема).**
  Причина: `_build_scenes`/`AssetManager` ловят часть ошибок, но нет полной
  схемы (обязательные поля, `version`, `items`, `assets`, события).
  Где: `game/logic/scenario_validator.py` или `scenario_version.py`.

- [ ] **Логирование ошибок сценариста.**
  Причина: сценарист должен видеть ошибки (неизвестная сцена, ресурс,
  событие). Сейчас — `print` в консоль.
  Где: единый логгер (`console.error` в вебе, файл в Panda3D).

- [ ] **`AssetManager` и `IAssetLoader`.**
  Причина: логика обсуждена (сценарий — «что» грузить, `AssetManager` —
  «как»), но код не написан.
  Где: `game/logic/asset_manager.py`, `game/logic/i_asset_loader.py`,
  `game/web/babylon_asset_loader.py`, `game/panda/panda_asset_loader.py`.

- [ ] **Валидация сценария (схема).**
  Причина: `_build_scenes`/`AssetManager` ловят часть ошибок, но нет полной
  схемы (обязательные поля, `version`, `items`, `assets`, события).
  Где: `game/logic/scenario_validator.py` или `scenario_version.py`.

- [ ] **Логирование ошибок сценариста.**
  Причина: сценарист должен видеть ошибки (неизвестная сцена, ресурс,
  событие). Сейчас — `print` в консоль.
  Где: единый логгер (`console.error` в вебе, файл в Panda3D).

---

## Архитектура и инфраструктура

- [ ] **`PandaInputSource` и `PandaPhysics`.**
  Причина: `panda/` — заглушки. Нужно реализовать, чтобы проверить, что логика не зависит от веба.
  Где: `game/panda/panda_input_source.py`, `game/panda/panda_physics.py`.

- [ ] **`README.md` — описание проекта.**
  Причина: сейчас пустой/минимальный. Нужно описать структуру, запуск, сценарий.
  Где: `README.md`.

- [ ] **Тесты логики без движка.**
  Причина: `GameLogic`, `WorldMap`, `InputStateBuilder` — чистый Python. Можно тестировать без браузера.
  Где: `tests/` (pytest или unittest).

- [ ] **Сохранение/загрузка.**
  Причина: прогресс игрока, настройки. Позже.
  Где: `localStorage` (веб), файл (Panda3D).

- [ ] **Вынести константы геймплея из кода в сценарий.**
  Причина: сейчас `GameConfig` (`max_hp`, `max_fuel`, `fuel_burn_per_second`,
  `landing_speed`, `storm_duration`, `hard_landing_vertical_speed`, ...),
  `LandingGearConfig` (`contact_points`, `max_landing_slope`, `landing_epsilon`),
  а также константы физики (`accel_forward`, `accel_strafe`, `accel_vertical`,
  `gravity`, `drag`, `yaw_speed`, `sink_speed`) захардкожены в Python.
  Их значения должны задаваться сценарием (JSON), чтобы менять баланс
  без правки кода и чтобы сценарий был единственным источником истины
  о параметрах игры. «Хотелка», не сейчас.
  Где: `game/logic/game_config.py`, `game/web/babylon_physics.py`,
  `main_web.py` (чтение параметров из сценария), `scenario_version.py`
  (версия формата при добавлении полей).

---

## Мелочи

- [ ] **Убрать отладочные `print`** (`main_menu_scene.py`, `web_input_source.py`) — или обернуть в `if DEBUG:`.
- [ ] **`index.html`:** убрать `babylon.gui.min.js` и обёртки, если не используем (или оставить, если вернёмся на GUI).
- [ ] **`_hit_test` в `MainMenuScene`:** добавить `px` (сейчас только `py`).
- [ ] **`show_error_on_overlay`:** экранировать HTML в сообщении об ошибке.
- [ ] **`world_map.py`:** дубликат `water_level_at` (определён дважды) — убрать.