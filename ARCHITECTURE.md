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
  - `ResultsScene`: `MENU_SELECT` → `"continue_selected"`.
  - `GameplayScene`: `FORWARD` → движение, `INTERACT` → действие.
  - Сценарий говорит только переходы.

- **Ресурсы (`assets`) — сценарий (что грузить), загрузка — движок (как).**
  - `AssetManager`/`IAssetLoader` — движок. Сценарий содержит `assets`
    (`path`, `type`). Фабрика (`BabylonAssetLoader`/`PandaAssetLoader`)
    решает, как грузить.

- **Параметры геймплея — сценарий (отложено, но принцип).**
  - `max_hp`, `fuel_burn_per_second`, `landing_speed`, `storm_duration` —
    в сценарий. `GameConfig` читается из сценария.

---

## 2. Структура проекта
project/
├── ARCHITECTURE.md
├── INTENTIONS.md
├── index.html
├── main_web.py
├── assets/
│ ├── images/
│ ├── models/
│ └── scenario/
│ └── main_scenario.json
├── scripts/
├── loaders/ # самодостаточная директория (вне game/)
│ ├── asset_manager.py
│ ├── i_asset_loader.py
│ └── asset_status.py
├── uplog/ # самодостаточная директория (вне game/)
│ ├── log_level.py
│ └── i_logger.py
└── game/
├── contracts/ # контракты между слоями (данные)
│ ├── action_frame.py
│ ├── intent.py
│ ├── input_state.py
│ ├── menu_action.py
│ ├── physics_intent.py
│ └── physics_report.py
├── input/ # механизмы ввода
│ ├── i_input_source.py
│ ├── input_config.py
│ ├── input_state_builder.py
│ ├── gameplay_input_mapper.py
│ └── menu_input_mapper.py
├── output/ # интерфейс вывода
│ └── i_output_adapter.py
├── logic/ # правила, состояние, сцены
│ ├── game_config.py
│ ├── game_logic.py
│ ├── game_scene_manager.py
│ ├── game_state.py
│ ├── scenario_version.py
│ └── scenes/
│ ├── gameplay_scene.py
│ ├── loading_gameplay_scene.py
│ ├── loading_results_scene.py
│ ├── main_menu_scene.py
│ └── results_scene.py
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


- **`/loaders/`** и **`/uplog/`** — самодостаточные, вне `game/`.
- **`game/contracts/`** — контракты между слоями.
- **`game/input/`**, **`game/output/`** — механизмы ввода/вывода.
- **`game/logic/`** — правила, состояние, сцены.
- **`game/web/`**, **`game/panda/`** — реализации.

---

## 3. Ввод

- **Три уровня:** физический ввод → `Intent` → событие.
  - Физический ввод: `KeyW`, `mouse_button_0`, `touch_0`.
  - `Intent`: `FORWARD`, `MENU_UP`, `POINTER_CLICK`.
  - Событие: `"play_selected"`, `"game_finished"`.

- **`InputConfig` превращает физический ввод в `Intent`.**
  - Один `Intent` может иметь несколько привязок.
  - Один физический код может быть в нескольких `Intent`.
  - Привязки — настройка движка, не сценарий.

- **`InputState` — снимок** (`axes` + `pointer_x`/`pointer_y`), не очередь.
  - Сцена хранит предыдущий `InputState` и вычисляет `just_pressed`.

- **Оси и кнопки унифицированы** в `axes: dict[Intent, AxisState]`.
  - `AxisState(value, active)`.
  - Гистерезис (0.7/0.3) для осей.

- **Ввод не версионируется.**

---

## 4. Сцены

- **Сцена** — то, что игрок видит сейчас.
  - Получает `InputState`, обрабатывает по-своему, возвращает событие
    (строку) или `None`, рисует через `IOutputAdapter`.
  - Не знает про другие сцены и переходы.

- **`GameSceneManager`** — арбитр.
  - Знает сцены и сценарий, переключает по событию.
  - Вызывает `asset_manager.flush(prev)` **после** `enter()` новой сцены.
  - Не знает, «что происходит» внутри сцены.

- **«Статичная/динамичная» — взгляд игрока, не движка.**
  - Для игрока меню — статичная (время стоит), геймплей — динамичная.
  - Для игры все сцены динамические.

- **«Игровое время» — метафора, не параметр.**
  - «Время тикает» = `dt` влияет на состояние. «Время стоит» = не влияет.

---

## 5. Вывод

- **`IOutputAdapter`** — интерфейс.
  - `render_gameplay`, `begin_2d`/`end_2d`, `draw_text`/`draw_rect`/
    `draw_progress_bar`.
  - Сцена рисует 2D в нормализованных координатах (0..1).

- **Веб:** 3D через Babylon, 2D через Babylon GUI.
  - Обёртки в `index.html`: `createFullscreenUI`, `createGuiText`,
    `createGuiRect`.
  - `draw_text` решает выравнивание по `x`: `x == 0.5` — центр, иначе —
    левый край (временно, до добавления `align` в интерфейс).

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
- **`IAssetLoader`** — `download()`, `progress()`, `status()`, `result()`,
  `error()`.
- **`AssetStatus`** — `PENDING`/`LOADING`/`DONE`/`FAILED` (общий для
  `AssetManager` и `IAssetLoader`).
- **`BabylonAssetLoader`** — веб-реализация (`.glb` через `window.loadModel`).
- **`PandaAssetLoader`** — позже.

---

## 8. Версионность

- **Версионность — только для сценария.** Ввод не версионируется.
- **`version` — строка `"Release.Minor"`** (`"0.1"`, `"0.12"`).
  - Сравнение покомпонентно.
- **Версия кода захардкожена**, знает **список** версий сценария, которые
  поддерживает. Сейчас — одна (`"0.1"`).
  - Если сценарий **в списке** — читается (для старых — через адаптеры).
  - Если **не в списке** — «Обновите игру».
- **`VersionAdapter`** — отдельный объект (пока заглушка).
- **Адаптеры пишут программисты.**
- **Ошибка сценариста — не ошибка игры.** Игра сообщает (лог, оверлей).

---

## 9. Сценарий (формат, текущая версия 0.1)

- **`version`** — `"0.1"`.
- **`initial`** — имя начальной сцены.
- **`scenes`** — словарь `имя → данные сцены`.
- **У сцены:** `title`, `items` (`[{label, event}]`), `assets`
  (`[{path, type}]`), `duration`, `transitions` (`event → next_scene`),
  `_comment` (для человека).
- **`_comment`** — на любом уровне, игра игнорирует.
- **Текущий `main_scenario.json`** — тестовая база, подлежит проработке.
  Неиспользуемые/непонятные места помечены `_comment`.

---

## 10. Открытые вопросы (в разработке)

- **Валидация/логирование полей** (лишние/отсутствующие, не стопая игру).
- **Параметры геймплея в сценарий** (структура `config`).
- **`assets`** — разбор `path` в `BabylonAssetLoader` (сейчас костыль).
- **`loading_failed`** — сообщение игроку (оверлей, «Повторить»).
- **`items` у `gameplay`** — пауза (Esc).
- **`results.items`** — перевод на `items`.
- **`VersionAdapter`** — реализация (список версий, адаптеры).