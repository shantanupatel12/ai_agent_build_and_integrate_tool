from tool_agent import Actor, ToolAgent, ToolRegistry, ToolRequest
from tool_agent.contract import ToolContract

orders = {"ORD-100": {"order_id": "ORD-100", "status": "shipped", "total": 42.50}}

def search_order(order_id: str) -> dict:
    return {"order": orders.get(order_id)}

def prepare_refund(order_id: str, reason: str) -> dict:
    # Demonstration only: prepare a proposal; never sends money or calls a payment API.
    return {"refund_status": "prepared_for_review", "order_id": order_id, "reason": reason}

registry = ToolRegistry()
registry.register(ToolContract("search_order", {"order_id": str}, "orders:read", "customer"), search_order)
registry.register(ToolContract("prepare_refund", {"order_id": str, "reason": str}, "refunds:prepare", "customer"), prepare_refund)
actors = {"customer-1": Actor("customer-1", frozenset({"orders:read", "refunds:prepare"}), frozenset({"customer"}))}
agent = ToolAgent(registry, actors)
print(agent.execute(ToolRequest("search_order", {"order_id": "ORD-100"}, "customer-1", "req-001")))
print("Evidence:", agent.evidence.export())
