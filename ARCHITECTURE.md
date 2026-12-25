# Архитектура

Устойчивые договорённости. Не задачи (они в `INTENTIONS.md`), а принципы,
которые не меняются без пересмотра.

---

## 1. Сценарий и движок

- **Сценарий — «что»**, **движок — «как»**.
  - Сценарий (JSON): сцены, переходы, пункты меню, ресурсы (что грузить),
    параметры геймплея (баланс). Это данные.
  - Движок (Python + Babylon/Panda3D): отрисовка, загрузка, физика,
    привязки ввода, интерпретация `Intent` сценой. Это код.

- **Контракт сценарий ↔ код — нерушим в рамках версии игры.**
  - Сценарист пишет сценарий, программист — реализацию сцены.
  - Имена сцен в сценарии ↔ реализации в коде (`_build_scenes`).
  - Если в сценарии новая сцена — программист пишет реализацию.
  - Если в коде «лажа» — сценарист правит сценарий.
  - Сценарий — место стыковки сценариста и программиста.

- **Неизвестное поле в сценарии** — логируется как ошибка, но не рушит игру.
- **Отсутствующее поле** — используется дефолт, логируется (для отладки).
- **`_comment`** — поле для человека (на любом уровне). Игра его игнорирует.
  Не считается «лишним полем» при логировании.

- **Привязки ввода — настройка движка, не часть сценария.**
  - `InputConfig` (`default_game_input_config()` / `default_menu_input_config()`)
    живёт в `game/input/`. Сценарий не содержит `"MENU_UP": ["KeyW"]`.
  - Причина: привязки платформозависимы (веб `KeyW`, Panda3D `"w"`).
    Сценарий должен быть платформонезависимым.

- **Интерпретация `Intent` — сцена (код), не сценарий.**
  - `MainMenuScene`: `MENU_SELECT` → событие из `items[selected]["event"]`.
  - `ResultsScene`: `MENU_SELECT` → `items[selected]["event"]`
    (`TRANSITION_CONTINUE_SELECTED`).
  - `GameplayScene`: `FORWARD` → движение, `INTERACT` → действие.
  - Сценарий говорит только переходы.

- **Ресурсы (`assets`) — сценарий (что грузить), загрузка — движок (как).**
  - `AssetManager`/`IAssetLoader` — движок. Сценарий содержит пути
    (`assets`, `helicopters`, `world`). Фабрика (`BabylonAssetLoader`/
    `JsonAssetLoader`, `PandaAssetLoader`) решает, как грузить.
  - **Модели вертолётов** — `loading_gameplay.helicopters`:
    список `{id, model, params}` (сейчас один, `id = "local"`).
    Закладка на мультиплеер: список моделей всех вертолётов.
  - **Параметры мира** — `loading_gameplay.world` (путь к JSON в
    `assets/worlds/`). Грузится в `loading_gameplay` через `AssetManager`
    (`JsonAssetLoader`).
  - **Параметры вертолёта** — `params.json` в директории модели
    (`assets/models/.../helicopter/params.json`), грузится в
    `loading_gameplay` вместе с моделью.
  - **Стартовая позиция** — `gameplay.start_pos` (сценарий).

- **Параметры геймплея — данные (не константы кода).**
  - Мир: `gravity`, `drag`, `sink_speed`, `storm_duration` — `world.json`
    (`GameConfig.ConfigLoad`, мутирующий — объект создаётся пустым в `start()`
    и заполняется в `loading_gameplay`).
  - Камера: `world.json` секция `camera` (`CameraConfig`, отдельно от
    `GameConfig`).
  - Вертолёт: `HelicopterConfig`/`LandingGearConfig` — `params.json`.
  - Магические числа в физике/логике/камере не допускаются: берутся из
    `GameConfig`/`HelicopterConfig`/`CameraConfig`.

---

## 2. Структура проекта
```
project/
├── ARCHITECTURE.md
├── INTENTIONS.md
├── LICENSE.md
├── index.html
├── error.html
├── main_web.py
├── assets/
│ ├── images/
│ ├── models/
│ │ └── debug/
│ │ └── helicopter/
│ │ ├── base_model.glb
│ │ └── params.json
│ ├── worlds/
│ │ └── debug_world.json
│ └── scenario/
│ ├── main_scenario.json
│ └── debug_scenario.json
├── scripts/
├── scenario/ # объект «Сценарий» (вне game/)
│ ├── init.py
│ ├── scenario.py # Scenario: async load, валидация, данные
│ ├── scenario_version.py # версионность (SUPPORTED_VERSION, адаптеры)
│ ├── scenes.py # имена сцен (константы) — контракт
│ └── transitions.py # имена переходов (константы) — контракт
├── loaders/ # самодостаточная директория (вне game/)
│ ├── asset_manager.py
│ ├── i_asset_loader.py
│ ├── asset_status.py
│ └── json_asset_loader.py # JSON через aio.get + json.loads
├── uplog/ # самодостаточная директория (вне game/)
│ ├── log_level.py
│ └── i_logger.py
└── game/
├── objects/ # переносимые игровые объекты
│ ├── helicopter.py # Helicopter, HelicopterState, FailureState,
│ │ # WinchState
│ ├── helicopter_config.py # HelicopterConfig, LandingGearConfig
│ └── player.py # Player, RoundState
├── contracts/ # контракты между слоями (данные)
│ ├── action_frame.py
│ ├── intent.py
│ ├── input_state.py
│ ├── menu_action.py
│ ├── physics_intent.py
│ ├── physics_report.py
│ └── camera_mode.py # CameraMode (FLIGHT/LOOK/WINCH)
├── input/ # механизмы ввода
│ ├── i_input_source.py
│ ├── input_config.py
│ ├── input_state_builder.py
│ ├── gameplay_input_mapper.py
│ └── menu_input_mapper.py
├── output/ # интерфейс вывода
│ └── i_output_adapter.py
├── logic/ # правила, состояние, сцены
│ ├── game_config.py # GameConfig (мир), CameraConfig
│ ├── game_logic.py
│ ├── game_scene_manager.py
│ ├── game_state.py # GameState, Scientist, Equipment, ...
│ └── scenes/
│ ├── gameplay_scene.py
│ ├── loading_gameplay_scene.py
│ ├── loading_results_scene.py
│ ├── main_menu_scene.py
│ ├── results_scene.py
│ └── error_scene.py
├── map/
│ ├── test_map.py
│ └── world_map.py
├── web/ # веб-реализации
│ ├── babylon_output.py
│ ├── babylon_physics.py
│ ├── babylon_asset_loader.py
│ ├── web_input_source.py
│ ├── web_logger.py
│ └── camera_controller.py
└── panda/ # Panda3D-реализации (позже)
├── panda_input_source.py
├── panda_main.py
├── panda_asset_loader.py
└── panda_logger.py
```

- **`/scenario/`**, **`/loaders/`**, **`/uplog/`** — самодостаточные, вне `game/`.
- **`game/objects/`** — переносимые объекты (вертолёт, игрок) и их конфиги;
  можно скопировать в другую игру.
- **`game/contracts/`** — контракты между слоями.
- **`game/input/`**, **`game/output/`** — механизмы ввода/вывода.
- **`game/logic/`** — правила, состояние, сцены.
- **`game/web/`**, **`game/panda/`** — реализации.

---

## 3. Ввод

- **Три уровня:** физический ввод → `Intent` → переход (строка).
  - Физический ввод: `KeyW`, `mouse_button_0`, `touch_0`.
  - `Intent`: `FORWARD`, `MENU_UP`, `POINTER_CLICK`.
  - Переход: `TRANSITION_*` (`"play_selected"`, `"game_finished"`).

- **`InputConfig` превращает физический ввод в `Intent`.**
  - Один `Intent` может иметь несколько привязок.
  - Один физический код может быть в нескольких `Intent`.
  - Привязки — настройка движка, не сценарий.

- **`InputState` — снимок** (`axes` + `pointer_x`/`pointer_y`), не очередь.
  - Сцена хранит предыдущий `InputState` и вычисляет `just_pressed`.
  - Метод чтения — `active(intent)`/`value(intent)`.

- **Оси и кнопки унифицированы** в `axes: dict[Intent, AxisState]`.
  - `AxisState(value, active)`.
  - Гистерезис (0.7/0.3) для осей.

- **Ввод не версионируется.**
- **Один клиент = один вертолёт = один игрок** (с одного устройства — один
  вертолёт). Управление другим вертолётом — только с другого устройства.

---

## 4. Сцены

- **Сцена** — то, что игрок видит сейчас.
  - Получает `InputState`, обрабатывает по-своему, возвращает переход
    (строку `TRANSITION_*`) или `None`, рисует через `IOutputAdapter`.
  - Не знает про другие сцены и переходы.
  - Сцены используют константы `TRANSITION_*`/`SCENE_*` (не строки) —
    кроме событий пунктов меню, которые берутся из `items[selected]["event"]`
    (это строки сценария, проверенные валидатором).

- **`GameSceneManager`** — арбитр.
  - Знает сцены и `Scenario`, переключает по переходу.
  - При неизвестном переходе / переходе в неизвестную сцену —
    `_switch_to(SCENE_ERROR)` (если `SCENE_ERROR` есть в сценах; иначе
    лог `ERROR` + остаться).
  - Вызывает `asset_manager.flush(prev)` **после** `enter()` новой сцены.
  - Не знает, «что происходит» внутри сцены.

- **«Статичная/динамичная» — взгляд игрока, не движка.**
  - Для игрока меню — статичная (время стоит), геймплей — динамичная.
  - Для игры все сцены динамические.

- **«Игровое время» — метафора, не параметр.**
  - «Время тикает» = `dt` влияет на состояние. «Время стоит» = не влияет.

- **Ошибка загрузки/валидации сценария** — показывается готовая `error.html`
  (сообщение через `sessionStorage`/`?msg=`, кнопка «Перезагрузить»).
  `main()` при исключении `scenario.load(...)` переходит на `error.html`.

- **`SCENE_ERROR`** — `ErrorScene` (код, 2D-текст через `IOutputAdapter`) для
  неизвестного перехода при загруженном сценарии. Не привязана к вебу.

---

## 5. Вывод

- **`IOutputAdapter`** — интерфейс.
  - `render_gameplay(state, reports)` — 3D + очистка 2D-слоя; `reports` —
    по всем вертолётам (`dict[id, PhysicsReport]`).
  - `begin_2d`/`end_2d` — для 2D-сцен (меню/загрузка/результаты/ошибка):
    скрыть 3D и очистить 2D.
  - `draw_text(x, y, text, size, color, align="left")` — `align`:
    `"left"`/`"center"`/`"right"` (хака `x == 0.5` нет).
  - `draw_rect(x, y, w, h, color)`.
  - `draw_progress_bar(x, y, w, h, value, color)`.
  - `set_helicopter_mesh(helicopter_id, mesh)` — положить/заменить меш
    вертолёта по `id` (закладка на мультиплеер).
  - Сцена рисует 2D в нормализованных координатах (0..1).

- **Геймплей:** `render_gameplay` (3D + очистка 2D), затем HUD через
  `draw_*` поверх (без `begin_2d`). **2D-сцены:** `begin_2d`/`end_2d`
  (3D скрыт).

- **Веб:** 3D через Babylon, 2D через Babylon GUI.
  - Обёртки в `index.html`: `createFullscreenUI`, `createGuiText`
    (`"left"`/`"center"`/`"right"`), `createGuiRect`.
  - `draw_text` использует `align`.

- **Panda3D:** 3D через Panda3D, 2D через `aspect2d`/`DirectGUI`.

- **HUD** — часть `IOutputAdapter`, рисуется сценой.

---

## 6. Логирование (`/uplog/`)

- **`ILogger`** — интерфейс: `uplog(level, message)`.
- **`LogLevel`** — `DEBUG`/`INFO`/`WARNING`/`ERROR`.
- **Один логгер на игру**, создаётся в `main_web.py`, передаётся **всем**
  объектам персонально (в конструктор).
- **Не глобальный** — нет модульной функции `uplog`.
- **`WebLogger`** — через `window.console.log` (кроссплатформенно), уровень
  в префиксе, фильтр по `min_level`.
- **`PandaLogger`** — позже.

---

## 7. Загрузка (`/loaders/`)

- **`AssetManager`** — универсальный загрузчик (вне `game/`).
  - Группы по имени сцены: `_queue`, `_active`, `_store`, `_retries`,
    `_retry_timers`, `_errors` — вложенные по группе, всегда `dict`.
  - `load(group, loaders)` — в `_queue[group]`. Уже в `_store` — игнор.
    В `_queue`/`_active` — сброс попыток.
  - `start()` — `_queue` → `_active`, `download()`.
  - `update(dt)` — `DONE` → `_store`, `FAILED` → `retry`.
  - `get(group, path)` / `results(group)` — только при `DONE`, иначе `None`.
  - `flush(group)` — удаляет вложенный словарь во всех очередях.
  - `clear(group, path)` / `clear_all()`.
  - `status()`/`progress()` — глобальные по всем группам.
- **`IAssetLoader`** — `download()`, `progress()`, `status()`, `result()`,
  `error()`.
- **`AssetStatus`** — `PENDING`/`LOADING`/`DONE`/`FAILED` (общий для
  `AssetManager` и `IAssetLoader`).
- **`BabylonAssetLoader`** — веб-реализация (`.glb` через `window.loadModel`).
  Путь разбирается в `_babylon_loader_from_path` (root_url/file_name).
- **`JsonAssetLoader`** — веб-реализация JSON (`aio.get` + `json.loads`) для
  `params.json`/`world.json`.
- **`PandaAssetLoader`** — позже.
- **Сцена загрузки не знает про веб:** `_build_scenes`/`_build_loaders`
  создают лоадеры (`BabylonAssetLoader`/`JsonAssetLoader`) и передают в
  `LoadingGameplayScene` готовый `loaders: dict[path, IAssetLoader]`.

---

## 8. Версионность (`/scenario/scenario_version.py`)

- **Версионность — только для сценария.** Ввод не версионируется.
- **`version` — строка `"Release.Minor"`** (`"0.1"`, `"0.12"`).
  - Сравнение покомпонентно.
- **Версия кода захардкожена**, знает **список** версий сценария, которые
  поддерживает. Сейчас — одна (`"0.1"`).
  - Если сценарий **в списке** — читается (для старых — через адаптеры).
  - Если **не в списке** — «Обновите игру».
- **`VersionAdapter`** — отдельный объект (пока заглушка).
- **Адаптеры пишут программисты.**
- **Версионность — внутри `Scenario.load()`** (часть загрузки сценария).

---

## 9. Сценарий (`/scenario/`, версия 0.1)

- **`Scenario`** — один на игру. Создаётся в `main_web.py`.
  - `async load(url)` — загрузить JSON, проверить версию, адаптировать,
    **валидировать** (строго: ошибка → `ValueError` → `error.html`).
  - Данные: `initial`, `scenes`, `transitions(scene)`, `is_valid()`.
  - **Не знает** про `GameSceneManager`, `AssetManager`, сцены (классы).
- **`scenes.py`** — имена сцен (строковые константы) — контракт.
- **`transitions.py`** — имена переходов (строковые константы) — контракт.
- **`scenario_version.py`** — версионность.
- **Формат JSON:**
  - `version` — `"0.1"` (обязательно).
  - `initial` — имя начальной сцены (может отсутствовать → первая сцена).
  - `scenes` — словарь `имя → данные сцены` (обязательно, не пуст).
  - У сцены: `title`, `items` (`[{label, event}]`), `transitions`
    (`event → next_scene`), `duration` (загрузка), `world` (путь к миру),
    `helicopters` (`[{id, model, params}]`), `start_pos` (`[x, y, z]`),
    `_comment` (для человека).
  - **`_comment`** — на любом уровне, игра игнорирует.
- **Валидация (строгая, ошибка → `ValueError`):**
  - `version` (в `adapt_scenario`).
  - `scenes` — словарь, не пуст.
  - `initial` (если есть) — в `scenes`; если нет — первый ключ `scenes`.
  - выбранная сцена (`initial`) — из `scenes.py` (иначе её не создать).
  - все `transitions` всех сцен ведут в сцены, присутствующие в `scenes`.
  - события переходов и `items[].event` — из `transitions.py`.
  - **Не ошибка (лог `WARNING`):** лишняя сцена (не из `scenes.py` / без
    перехода) — игнорируется; лишние поля (кроме `_comment`).
  - **Отменено:** требование `items ≥1`/`transitions ≥1` (сцены загрузки без
    элементов управления).
- **`main_scenario.json`** — игровой (в проработке, пустой).
- **`debug_scenario.json`** — отладочный (текущая база): `loading_gameplay`
  с `world`/`helicopters`, `gameplay` с `start_pos`.

---

## 10. Объекты (`game/objects/`)

- **`Helicopter`** (`helicopter.py`) — переносимый объект:
  - `config: Optional[HelicopterConfig]`; `ConfigSet(config)`.
  - `state: HelicopterState` (`FLYING`/`LANDED`/`FALLING`/`CRASHED`).
  - `failure: FailureState` (`NONE`/`OUT_OF_FUEL`/`STORM_PEAK`) — только
    необратимые отказы.
  - `crash_reason: str` — причина крушения (для отладки).
  - `map_position`, `rotation`, `hp`, `fuel`, `winch_state`, `winch_length`,
    `cargo_attached_id`, `is_landing_mode`, `control_disturbed`,
    `control_disturbed_remaining`, `ground_contact`.
  - `is_landed` — **property** (`state == LANDED`), не поле.
  - `StateReset()` — сброс состояния из конфига.
- **`HelicopterConfig`/`LandingGearConfig`** (`helicopter_config.py`):
  - `HelicopterConfig.ConfigLoad(params)`.
  - `LandingGearConfig`: `contact_points`, `max_landing_slope`,
    `landing_epsilon`, `safe_landing_vertical_speed`,
    `hard_landing_vertical_speed`, `landing_speed`,
    `landing_speed_tolerance`, `landing_descend_factor`.
- **`Player`** (`player.py`):
  - `id`, `round_state: RoundState` (`IN_PROGRESS`/`WIN`/`LOSE`/`DRAW`),
    `helicopter_id: Optional[str]`.
  - Закладка на мультиплеер: у каждого игрока свой `RoundState`.
- **`GameState`** (`game/logic/game_state.py`):
  - `config: GameConfig`, `helicopters: dict[id, Helicopter]`,
    `players: dict[id, Player]`, `local_id = "local"`,
    `scientists`, `equipment`, `storm_remaining`.
  - `local_helicopter()`, `local_player()`, `slots_used(id)`/`slots_free(id)`.
  - Локальный игрок создаётся в `__post_init__`.
- **`GameLogic`**:
  - `tick(helicopter_id, frame, report, dt)`: `_apply_report`, шторм
    (`_fail(STORM_PEAK)`), топливо (`_fail(OUT_OF_FUEL)`), таймер
    `control_disturbed`, `_make_intent`.
  - `_fail` — необратимый отказ → `FALLING` (не сразу `CRASHED`).
  - `_disturb(heli, duration)` — временное воздействие (ветер): флаг+таймер,
    `state` не меняется.
  - `_crash(heli, reason)` — по событию → `CRASHED`, `crash_reason`,
    `local_player.round_state = LOSE` (сингл; закладка: в мультиплеере — по
    окончанию раунда).
  - `is_landed` — property.
  - `LandingGearConfig.landing_descend_factor` — для `LAND`.
  - `landing_speed_tolerance` — автопилот посадки.

---

## 11. Физика (`/game/web/babylon_physics.py`)

- `HeliPhysicsState` — на вертолёт; `dict[id, state]` (закладка на мультиплеер).
- `BabylonPhysics(world_map, game_config, start_pos=...)`.
- `step(helicopter_id, heli_config, intent, dt)` — `accel_*`, `yaw_speed`,
  `landing_gear` — из `HelicopterConfig`; `gravity`, `drag`, `sink_speed` —
  из `GameConfig`.
- `reset(helicopter_id, start_pos=None)` — дефолт `_default_start_pos`.
- `events` пока пуст (груз/лебёдка/столкновения — отложено).
- `GameConfig` — один объект: создаётся пустым в `start()`, заполняется
  мутирующим `ConfigLoad` в `loading_gameplay`; `state.config` и
  `physics.game_config` — один объект.

---

## 12. Камера (`/game/web/camera_controller.py`)

- `CameraMode` — в `game/contracts/camera_mode.py` (`FLIGHT`/`LOOK`/`WINCH`).
- `WebCameraController(scene, canvas, camera_config)` — создаётся в
  `main_web.py` (`start()`) с `CameraConfig.ConfigDefault()` (меню видно в 3D).
- `CameraConfigSet(camera_config)` — применяет настройки из `world.json`
  (в `loading_gameplay`), вызывает `reset()`.
- `reset()` — `FLIGHT`, параметры из `_config`.
- `update(report, mode)`:
  - `FLIGHT` — за вертолётом, чуть сверху (`alpha = -yaw - π/2`, `beta`/
    `radius` из настроек; при входе из `LOOK`/`WINCH` — сброс `beta`/`radius`).
  - `LOOK` — обзор: игрок вращает вокруг вертолёта (`target` на вертолёте,
    не отцепляется).
  - `WINCH` — закладка (камера за крюком лебёдки, не реализовано).
- Настройки камеры — `world.json` секция `camera`, `CameraConfig` отдельно от
  `GameConfig`.

---

## 13. Сцены (`/game/logic/scenes/`)

- **`MainMenuScene(items, title)`** — `MENU_UP`/`MENU_DOWN`/`MENU_SELECT`/
  `POINTER_CLICK`; `_hit_test(px, py)` с `px`; событие из
  `items[selected]["event"]`.
- **`LoadingGameplayScene(asset_manager, loaders, helicopters, world_path,
  state, output, camera, logger, duration, title)`**:
  - `enter()`: `asset_manager.load(GROUP_NAME, loaders)` + `start()`.
  - на `DONE`: мир → `state.config.ConfigLoad(world)`; `camera` →
    `CameraConfig.ConfigLoad` → `camera.CameraConfigSet`; вертолёты →
    `HelicopterConfig.ConfigLoad` → `Helicopter()` → `ConfigSet` →
    `StateReset` → `state.helicopters[id]`; меш →
    `output.set_helicopter_mesh(id, mesh)`.
  - отсутствие `world`/`camera`/`params`/`model` → `WARNING`.
  - не знает про веб (готовые `loaders`).
- **`GameplayScene(state, logic, physics, camera_controller, mapper,
  start_report, start_pos, output)`**:
  - `enter()`: `heli.StateReset()`, `local_player.round_state =
    IN_PROGRESS`, `storm_remaining = config.storm_duration`,
    `scientists.clear()`, `equipment.clear()`, `physics.reset(local_id,
    start_pos)`, `camera.reset()`, `last_report` из `start_pos`.
  - `update()`: `logic.tick(local_id, frame, report, dt)`,
    `physics.step(local_id, heli.config, intent, dt)`,
    `camera.update(report, mode)`; окончание — `local_player.round_state !=
    IN_PROGRESS` → `TRANSITION_GAME_FINISHED`.
  - `render()`: `output.render_gameplay(state, {local_id: last_report})` +
    HUD (`draw_rect`/`draw_text`, топливо прижато к правому краю с отступом).
  - без `asset_manager`/`HELICOPTER_PATH`/`GROUP_NAME`.
- **`LoadingResultsScene(duration, title)`** — заглушка.
- **`ResultsScene(state, items)`** — пункты из `results.items`; выбор как в
  меню; заголовок по `local_player.round_state` (WIN/LOSE/DRAW); статистика;
  `crash_reason` из `heli.crash_reason`.
- **`ErrorScenGjcnhje(message)`** — 2D-текст через `IOutputAdapter`; для
  `SCENE_ERROR` (неизвестный переход при загруженном сценарии).

---

## 14. Открытые вопросы (в разработке)

- **Груз и лебёдка** (`Equipment`, `Scientist`, `WinchState`, события
  физики) — отложено.
- **Зоны ветра и шторм** — `_disturb`/`control_disturbed` заложены, ветер
  не реализован.
- **Здание эвакуации и зона выгрузки** — отложено.
- **Заправка и ремонт** — отложено.
- **Победа/поражение: полные условия** — сейчас `LOSE` по крушению; победа —
  позже.
- **`continue_game`, `settings`, `quit`** — заглушки в `_build_scenes`?
  (сцены из `scenes.py`, но реализации нет — см. `INTENTIONS.md`).
- **`AssetManager` — логирование** (`FAILED`/retry) — нет логгера в
  конструкторе.
- **`VersionAdapter`** — реализация.
- **`Scenario` — универсальность (Panda3D)** — `aio` в `load`.
- **`Panda*`** — заглушки.
- **Мультиплеер** — закладки (`dict[id, ...]`, `local_id`, `helicopters`,
  `Player`, `RoundState`, комментарии), сервер/сеть — позже.
