from typing import Any

from instrument.src.abstract.manager.context import Context


class ContextMixin:
    def __init__(
        self,
        *args,
        context_data: dict[str, Any] | None = None,
        **kwargs,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.context: Context = Context(context_data)
