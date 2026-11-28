# game/panda/panda_input_source.py — заглушка, но структура ясна
class PandaInputSource:
    def __init__(self, config: InputConfig) -> None:
        self._config = config
        # Panda3D: base.accept("w", self._on_forward)
        # Но можно и через события клавиатуры: base.accept("w", ...)
        for action, bindings in config.bindings.items():
            for b in bindings:
                if b.device == "key":
                    # В Panda3D код клавиши — это строка "w", "space", "shift"
                    panda_key = self._map_to_panda_key(b.code)
                    base.accept(panda_key, self._make_handler(action))

