import abc
from copy import deepcopy
from typing import Any, TypeVar

from instrument.src.abstract.manager import Context
from instrument.src.abstract.manager.formatting import Formatter

T = TypeVar("T", bound=Formatter)


class Handler(abc.ABC):
    __handler_name__ = None

    def __init__(self, *args, context: Context | None = None, **kwargs) -> None:
        self.context: Context | None = context
        self.name = (
            self.__handler_name__
            or self.__class__.__name__.replace("Handler", "").lower()
        )

    def execute(self, data: Any) -> Any:
        return self.handle(data=data)

    @abc.abstractmethod
    def handle(self, data: Any) -> Any:
        pass


class FormatHandler(Handler):
    format_after_handle: bool = False
    format_many: bool = False
    formatters_classes: list[T] | None = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.formatters_classes: list[T] = self.formatters_classes or []

    def process_formatters(self, data: Any) -> Any:
        formatted_data = deepcopy(data)
        for formatter_class in self.formatters_classes:
            formatter = formatter_class(context=self.context)
            formatter_data = formatter.run(data=data)

            if formatter_data:
                formatted_data.update(formatter_data)

        return formatted_data

    def format(self, data: Any) -> Any:
        """
        Formating data.

        This method can format data by itself or call process_formatters method
        to delegate formatting to Formatter objects.
        """
        prepared_data = data if self.format_many else [data]
        formatted_data = [self.process_formatters(item) for item in prepared_data]
        return formatted_data if self.format_many else formatted_data[0]

    def execute(self, data: Any) -> Any:
        if self.format_after_handle:
            handler_data = self.handle(data=data)
            return self.format(handler_data)

        formatted_data = self.format(data)
        return self.handle(data=formatted_data)

    @abc.abstractmethod
    def handle(self, data: Any) -> Any:
        pass
