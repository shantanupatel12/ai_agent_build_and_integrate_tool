from .models import Actor, ToolRequest, ToolResult
from .registry import ToolRegistry
from .policy import authorize
from .state import ExecutionState
from .evidence import EvidenceLog
from .recovery import safe_error

class ToolAgent:
    def __init__(self, registry: ToolRegistry, actors: dict[str, Actor], state: ExecutionState | None = None,
                 evidence: EvidenceLog | None = None) -> None:
        self.registry = registry
        self.actors = actors
        self.state = state or ExecutionState()
        self.evidence = evidence or EvidenceLog()

    def execute(self, request: ToolRequest) -> ToolResult:
        entry = self.registry.get(request.tool_name)
        if entry is None:
            return self._finish(request, "rejected", "unknown_tool")
        contract, handler = entry
        valid, reason = contract.validate(request.arguments)
        if not valid:
            return self._finish(request, "rejected", reason)
        actor = self.actors.get(request.actor_id)
        allowed, reason = authorize(actor, contract)
        if not allowed:
            return self._finish(request, "denied", reason)
        if request.request_id in self.state.completed:
            prior = self.state.completed[request.request_id]
            return ToolResult("replayed", dict(prior), "duplicate_request_id", None)
        if self.state.call_counts[contract.name] >= contract.max_calls:
            return self._finish(request, "blocked", "rate_limit_exceeded")
        try:
            data = handler(**request.arguments)
            if not isinstance(data, dict):
                raise TypeError("handler_must_return_dict")
        except Exception as exc:
            return self._finish(request, "failed", safe_error(exc))
        self.state.call_counts[contract.name] += 1
        self.state.completed[request.request_id] = dict(data)
        evidence_id = self.evidence.add(request.request_id, request.tool_name, request.actor_id, "success")
        return ToolResult("success", dict(data), evidence_id=evidence_id)

    def _finish(self, request: ToolRequest, status: str, reason: str | None) -> ToolResult:
        evidence_id = self.evidence.add(request.request_id, request.tool_name, request.actor_id, status, reason)
        return ToolResult(status, error=reason, evidence_id=evidence_id)
