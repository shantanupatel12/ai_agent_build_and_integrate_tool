# Topic 3 — Build and Integrate Tools

A small, deterministic Python implementation of a safe tool-integration layer for an AI agent. It demonstrates how an agent can request a registered capability while a trusted backend validates the contract, checks actor permissions, applies a call limit, prevents replay, invokes an adapter, and records redacted evidence.

## Safety boundary

**Tool selection is not authorization.** A model or caller may suggest a tool name and arguments, but the backend remains responsible for validating the request and deciding whether execution is allowed. This project uses local mock handlers only. `prepare_refund` creates a review proposal; it does not contact a payment provider or move money.

## Flow

`Agent request → Registry lookup → Contract validation → Actor/capability/scope authorization → Replay and rate-limit checks → Adapter invocation → Result + redacted evidence`

Rejected or unauthorized requests never reach the handler. Adapter exceptions are contained and returned as stable error labels rather than leaking provider details.

## Project structure

```text
src/tool_agent/
  models.py      # Actor, ToolRequest, ToolResult
  contract.py    # Typed tool contract and argument validation
  registry.py    # Explicit tool registration and lookup
  policy.py      # Capability and scope authorization
  core.py        # Controlled execution pipeline
  state.py       # Replay tracking and call counters
  evidence.py    # Redacted audit records
  recovery.py    # Safe adapter error mapping
examples/demo.py # Local mock order/refund-preparation example
tests/           # Nine acceptance-oriented test cases
```

## Run locally

Python 3.10+ is required.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python examples/demo.py
```

## Test coverage

- TC01: valid primary flow and evidence
- TC02: missing or incorrectly typed arguments
- TC03: unknown tool
- TC04: missing capability and incorrect scope
- TC05: duplicate request replay
- TC06: per-tool rate limit
- TC07: adapter exception containment
- TC08: evidence excludes private argument values
- TC09: retry after a failed attempt using a new request ID

## Scope and limitations

This is a teaching reference, not a production authorization service. State is in-memory and resets when the process restarts. Rate limits are process-local; there is no distributed locking, persistent idempotency store, real authentication, network timeout enforcement, or external API integration. The example uses synthetic order data. A production system would need durable idempotency, authenticated identity, server-side policy storage, observability, and adapter-specific timeout/retry controls.
