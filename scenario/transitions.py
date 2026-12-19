"""Имена переходов. Контракт между сценаристом и программистом.
Сценарист: используйте эти строки в JSON (transitions, items[].event).
Программист: используйте эти константы в коде (сцена возвращает их).
"""

# Меню
TRANSITION_CONTINUE_SELECTED = "continue_selected"
TRANSITION_NEW_GAME_SELECTED = "new_game_selected"
TRANSITION_PLAY_SELECTED = "play_selected"
TRANSITION_SETTINGS_SELECTED = "settings_selected"
TRANSITION_QUIT_SELECTED = "quit_selected"
TRANSITION_BACK_SELECTED = "back_selected"

# Пауза / геймплей
TRANSITION_RESUME = "resume"
TRANSITION_SETTINGS = "settings"
TRANSITION_QUIT_TO_MENU = "quit_to_menu"

# Загрузка
TRANSITION_LOADING_DONE = "loading_done"
TRANSITION_LOADING_FAILED = "loading_failed"

# Геймплей
TRANSITION_GAME_FINISHED = "game_finished"