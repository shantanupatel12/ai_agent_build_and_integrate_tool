"""Small redacted audit trail. Argument values are never copied into evidence."""
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from uuid import uuid4

@dataclass
class EvidenceRecord:
    evidence_id: str
    request_id: str
    tool_name: str
    actor_id: str
    status: str
    reason: str | None
    timestamp: str

class EvidenceLog:
    def __init__(self) -> None:
        self.records: list[EvidenceRecord] = []

    def add(self, request_id: str, tool_name: str, actor_id: str, status: str, reason: str | None = None) -> str:
        evidence_id = "ev_" + uuid4().hex[:12]
        self.records.append(EvidenceRecord(evidence_id, request_id, tool_name, actor_id, status, reason,
            datetime.now(timezone.utc).isoformat()))
        return evidence_id

    def export(self) -> list[dict]:
        return [asdict(record) for record in self.records]
