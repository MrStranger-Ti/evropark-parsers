import abc
from typing import Any, Iterable

from src.abstract.manager import Context


class Formatter(abc.ABC):
    formatting_fields: Iterable[str] | None = None

    def __init__(self, context: Context | None = None) -> None:
        self.context: Context | None = context
        self.formatting_fields: Iterable[str] = self.formatting_fields or []

    def run(self, data: dict[str, Any]) -> dict[str, Any]:
        formatting_values = {
            field_name: field_value
            for field_name, field_value in data.items()
            if field_name in self.formatting_fields
        }

        if len(formatting_values) == 0:
            return self.format()

        elif len(formatting_values) == 1:
            return self.format(formatting_values.popitem()[1])

        else:
            return self.format(formatting_values)

    @abc.abstractmethod
    def format(self, value: dict[str, Any] | Any | None = None) -> dict[str, Any]:
        pass
