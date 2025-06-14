from typing import Any


class Context:
    def __init__(self, initial: dict[str, Any] | None = None) -> None:
        self._context: dict[str, Any] = initial or {}

    def __getitem__(self, item) -> Any:
        return self._context[item]

    def __setitem__(self, key: str, value: Any) -> None:
        self._context[key] = value
