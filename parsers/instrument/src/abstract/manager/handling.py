import abc
import logging
from copy import deepcopy
from typing import Any, TypeVar, Iterable

from src.abstract.manager import Context
from src.abstract.manager.formatting import Formatter

T = TypeVar("T", bound=Formatter)


class Handler(abc.ABC):
    def __init__(self, *args, context: Context | None = None, **kwargs) -> None:
        self.context: Context | None = context

    def execute(self, data: Any) -> Any:
        return self.handle(data=data)

    @abc.abstractmethod
    def handle(self, data: Any) -> Any:
        pass


class FormatHandler(Handler):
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

    def format(self, data: Iterable[Any] | Any) -> Any:
        """
        Formating data.

        This method can format data by itself or call process_formatters method
        to delegate formatting to Formatter objects.
        """
        prepared_data = data if self.format_many else [data]
        formatted_data = [self.process_formatters(item) for item in prepared_data]
        return formatted_data if self.format_many else formatted_data[0]

    def handle(self, data: Any) -> Any:
        formatted_data = self.format(data)
        return formatted_data
