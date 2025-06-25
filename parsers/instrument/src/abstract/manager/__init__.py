__all__ = [
    "DataManager",
    "Handler",
    "Formatter",
    "FormatHandler",
    "Context",
]

from typing import Any, TypeVar

from src.abstract.manager.context import Context
from src.abstract.manager.formatting import Formatter
from src.abstract.manager.handling import Handler, FormatHandler

T = TypeVar("T", bound=Handler)


class DataManager:
    def __init__(
        self,
        handlers_classes: list[type[T]],
        context_data: dict[str, Any] = None,
    ) -> None:
        self.handlers_classes: list[type[T]] = handlers_classes
        self.context: Context = Context(initial=context_data)

    def _run_handlers(self, data: Any) -> None:
        for handler_class in self.handlers_classes:
            handler = handler_class(context=self.context)
            data = handler.execute(data=data)

    def manage(self, data: Any) -> None:
        self._run_handlers(data)
