"""Версионность сценария и обратная совместимость."""

SUPPORTED_VERSION = "0.1"


def parse_version(v: str) -> tuple[int, int]:
    """'0.12' -> (0, 12)."""
    parts = v.split(".")
    if len(parts) != 2:
        raise ValueError(f"invalid version format: {v!r} (expected 'Release.Minor')")
    return (int(parts[0]), int(parts[1]))


def compare_versions(a: str, b: str) -> int:
    """-1 если a < b, 0 если a == b, 1 если a > b."""
    pa = parse_version(a)
    pb = parse_version(b)
    if pa < pb:
        return -1
    if pa > pb:
        return 1
    return 0


# --- Адаптеры формата ---
# Каждый адаптер: (scenario: dict) -> dict, преобразует версию N в N+1.
# Пока адаптеров нет (текущая версия 0.1 — единственная).
# Когда появится 0.2, добавится adapt_0_1_to_0_2.

_ADAPTERS: dict[str, callable] = {
    # "0.1": adapt_0_1_to_0_2,   # пример: из 0.1 в 0.2
}


def adapt_scenario(scenario: dict) -> dict:
    """
    Приводит сценарий к SUPPORTED_VERSION.
    - Если версия совпадает — возвращает как есть.
    - Если старше — применяет цепочку адаптеров.
    - Если новее — ValueError.
    """
    version = scenario.get("version")
    if version is None:
        raise ValueError("scenario: missing 'version'")

    cmp = compare_versions(version, SUPPORTED_VERSION)
    if cmp == 0:
        return scenario
    if cmp > 0:
        raise ValueError(
            f"scenario version {version} is newer than supported {SUPPORTED_VERSION}"
        )

    # version < SUPPORTED_VERSION: применяем адаптеры по цепочке
    current = scenario
    current_version = version
    while compare_versions(current_version, SUPPORTED_VERSION) < 0:
        adapter = _ADAPTERS.get(current_version)
        if adapter is None:
            raise ValueError(
                f"no adapter from version {current_version} "
                f"(supported: {SUPPORTED_VERSION})"
            )
        current = adapter(current)
        current_version = current["version"]
    return current
