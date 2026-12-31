from collections.abc import Callable
from typing import Any
from .contract import ToolContract

class ToolRegistry:
    def __init__(self) -> None:
        self._entries: dict[str, tuple[ToolContract, Callable[..., dict[str, Any]]]] = {}

    def register(self, contract: ToolContract, handler: Callable[..., dict[str, Any]]) -> None:
        if contract.name in self._entries:
            raise ValueError(f"tool_already_registered:{contract.name}")
        self._entries[contract.name] = (contract, handler)

    def get(self, name: str) -> tuple[ToolContract, Callable[..., dict[str, Any]]] | None:
        return self._entries.get(name)

    def names(self) -> tuple[str, ...]:
        return tuple(sorted(self._entries))
