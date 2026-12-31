import pytest
from tool_agent import Actor, ToolAgent, ToolRegistry, ToolRequest
from tool_agent.contract import ToolContract

@pytest.fixture
def setup_agent():
    calls = []
    def lookup(order_id: str):
        calls.append(order_id)
        return {"order_id": order_id, "status": "shipped"}
    registry = ToolRegistry()
    registry.register(ToolContract("search_order", {"order_id": str}, "orders:read", "customer", max_calls=2), lookup)
    actors = {
        "allowed": Actor("allowed", frozenset({"orders:read"}), frozenset({"customer"})),
        "no_cap": Actor("no_cap", frozenset(), frozenset({"customer"})),
        "wrong_scope": Actor("wrong_scope", frozenset({"orders:read"}), frozenset({"admin"})),
    }
    return ToolAgent(registry, actors), calls

def req(name="search_order", args=None, actor="allowed", rid="r1"):
    return ToolRequest(name, args if args is not None else {"order_id": "ORD-1"}, actor, rid)

def test_tc01_valid_request_executes_and_records_evidence(setup_agent):
    agent, calls = setup_agent
    result = agent.execute(req())
    assert result.status == "success"
    assert result.data["status"] == "shipped"
    assert result.evidence_id and len(calls) == 1

def test_tc02_missing_or_wrong_argument_is_rejected_before_handler(setup_agent):
    agent, calls = setup_agent
    assert agent.execute(req(args={})).status == "rejected"
    assert agent.execute(req(args={"order_id": 123}, rid="r2")).status == "rejected"
    assert calls == []

def test_tc03_unknown_tool_is_rejected(setup_agent):
    agent, calls = setup_agent
    assert agent.execute(req(name="delete_everything")).error == "unknown_tool"
    assert calls == []

def test_tc04_capability_and_scope_are_enforced(setup_agent):
    agent, calls = setup_agent
    assert agent.execute(req(actor="no_cap")).status == "denied"
    assert agent.execute(req(actor="wrong_scope", rid="r2")).status == "denied"
    assert calls == []

def test_tc05_replay_does_not_repeat_side_effect(setup_agent):
    agent, calls = setup_agent
    assert agent.execute(req()).status == "success"
    assert agent.execute(req()).status == "replayed"
    assert calls == ["ORD-1"]

def test_tc06_rate_limit_blocks_additional_calls(setup_agent):
    agent, calls = setup_agent
    agent.execute(req(rid="r1"))
    agent.execute(req(rid="r2"))
    assert agent.execute(req(rid="r3")).status == "blocked"
    assert len(calls) == 2

def test_tc07_adapter_failure_is_contained():
    registry = ToolRegistry()
    def broken(order_id: str): raise RuntimeError("sensitive provider detail")
    registry.register(ToolContract("search_order", {"order_id": str}, "orders:read", "customer"), broken)
    agent = ToolAgent(registry, {"u": Actor("u", frozenset({"orders:read"}), frozenset({"customer"}))})
    result = agent.execute(req(actor="u"))
    assert result.status == "failed"
    assert "sensitive provider detail" not in (result.error or "")

def test_tc08_evidence_does_not_store_argument_values(setup_agent):
    agent, _ = setup_agent
    agent.execute(req(args={"order_id": "PRIVATE-ORDER-123"}))
    assert "PRIVATE-ORDER-123" not in str(agent.evidence.export())

def test_tc09_failed_call_can_be_retried_with_new_request_id():
    attempts = []
    def intermittent(order_id: str):
        attempts.append(order_id)
        if len(attempts) == 1: raise TimeoutError()
        return {"ok": True}
    registry = ToolRegistry()
    registry.register(ToolContract("search_order", {"order_id": str}, "orders:read", "customer"), intermittent)
    agent = ToolAgent(registry, {"u": Actor("u", frozenset({"orders:read"}), frozenset({"customer"}))})
    assert agent.execute(req(actor="u", rid="first")).status == "failed"
    assert agent.execute(req(actor="u", rid="second")).status == "success"
