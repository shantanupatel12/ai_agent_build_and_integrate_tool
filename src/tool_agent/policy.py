from .models import Actor
from .contract import ToolContract

def authorize(actor: Actor | None, contract: ToolContract) -> tuple[bool, str | None]:
    if actor is None:
        return False, "unknown_actor"
    if contract.capability not in actor.capabilities:
        return False, "missing_capability"
    if contract.scope not in actor.scopes:
        return False, "scope_not_allowed"
    return True, None
