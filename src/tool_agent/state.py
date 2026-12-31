from collections import Counter

class ExecutionState:
    """Tracks replay keys and per-tool call counts for this process."""
    def __init__(self) -> None:
        self.completed: dict[str, dict] = {}
        self.call_counts: Counter[str] = Counter()
