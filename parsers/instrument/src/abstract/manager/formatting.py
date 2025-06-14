import abc
from typing import Any

from instrument.src.abstract.manager import Context


class Formatter(abc.ABC):
    formatting_field: str | None = None

    def __init__(self, context: Context | None = None) -> None:
        self.context: Context | None = context
        self.formatting_field: str = self.formatting_field or ""

    def run(self, data: dict[str, Any]) -> dict[str, Any]:
        formatting_field_value = data.get(self.formatting_field)
        return self.format(formatting_field_value)

    @abc.abstractmethod
    def format(self, value: Any) -> dict[str, Any]:
        pass
