from enum import Enum, auto


class AssetStatus(Enum):
    PENDING = auto()     # ещё не начата
    LOADING = auto()     # в процессе
    DONE = auto()        # успешно завершена (все ресурсы загружены)
    FAILED = auto()      # ошибка (хотя бы один ресурс FAILED после всех попыток)
