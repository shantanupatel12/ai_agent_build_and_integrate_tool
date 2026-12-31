"""Tool contracts: explicit names, required fields and primitive type checks."""
from dataclasses import dataclass
from typing import Any

@dataclass(frozen=True)
class ToolContract:
    name: str
    required_fields: dict[str, type]
    capability: str
    scope: str
    max_calls: int = 10

    def validate(self, arguments: dict[str, Any]) -> tuple[bool, str | None]:
        if not isinstance(arguments, dict):
            return False, "arguments_must_be_object"
        missing = [key for key in self.required_fields if key not in arguments]
        if missing:
            return False, "missing_fields:" + ",".join(sorted(missing))
        for key, expected in self.required_fields.items():
            value = arguments[key]
            if expected is int and isinstance(value, bool):
                return False, f"invalid_type:{key}"
            if not isinstance(value, expected):
                return False, f"invalid_type:{key}"
        return True, None
