__all__ = [
    "DataManager",
    "Handler",
    "Formatter",
    "FormatHandler",
    "Context",
]

from typing import Any, TypeVar

from instrument.src.abstract.manager.context import Context
from instrument.src.abstract.manager.formatting import Formatter
from instrument.src.abstract.manager.handling import Handler, FormatHandler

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
        # prepared_data = self.manage_before(data=data)
        self._run_handlers(data)


#         self.manage_after(data=prepared_data)

# def manage_before(self, data: Any) -> Any:
#     """
#     Preparing data before handling.
#     """
#     return data
#
# def manage_after(self, data: Any) -> None:
#     """
#     Finish managing data after handling.
#     """
#     return None
