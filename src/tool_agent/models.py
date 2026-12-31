from dataclasses import dataclass, field
from typing import Any

@dataclass(frozen=True)
class Actor:
    actor_id: str
    capabilities: frozenset[str] = field(default_factory=frozenset)
    scopes: frozenset[str] = field(default_factory=frozenset)

@dataclass(frozen=True)
class ToolRequest:
    tool_name: str
    arguments: dict[str, Any]
    actor_id: str
    request_id: str

@dataclass(frozen=True)
class ToolResult:
    status: str
    data: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    evidence_id: str | None = None
