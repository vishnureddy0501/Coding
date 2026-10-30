# Round 3 — Implementation Blueprint

Build a small **Recruiting Research Agent**. It accepts a hiring requirement, searches an approved candidate source, explains matches using evidence, and drafts—but does not send—outreach.

## 1. Define the contract

Input:

```json
{
  "role": "Backend Engineer",
  "must_have": ["Java", "distributed systems"],
  "location": "Bengaluru",
  "max_results": 5
}
```

Terminal output:

```json
{
  "status": "completed",
  "matches": [],
  "drafts": [],
  "evidence": [],
  "warnings": []
}
```

## 2. Define tools

- `search_candidates(query, limit)` — read-only
- `get_candidate(candidate_id)` — read-only, permission checked
- `draft_outreach(candidate_id, role_id)` — produces text only

Keep `send_outreach` out of the first version. If added, make it a separate write tool requiring confirmation and an idempotency key.

## 3. Implement the controlled loop

```python
MAX_STEPS = 8

def run_agent(goal, actor):
    state = {"goal": goal, "observations": [], "actions": []}

    for step in range(MAX_STEPS):
        decision = model_decide(compact_context(state))
        validate_decision_schema(decision)

        if decision.action == "finish":
            return validate_final_result(decision.result, state)

        tool = TOOL_REGISTRY.get(decision.action)
        if tool is None:
            state["observations"].append({"error": "unknown_tool"})
            continue

        authorize(actor, tool, decision.arguments)
        fingerprint = action_fingerprint(decision)
        reject_repeated_action(state, fingerprint)

        result = execute_with_timeout(tool, decision.arguments)
        audit(actor, decision, result)
        state["actions"].append(fingerprint)
        state["observations"].append(compact(result))

    return {"status": "needs_review", "reason": "step_limit_reached"}
```

In a real implementation, catch typed errors, retry only retryable failures, redact sensitive audit fields, and persist checkpoints where tasks are long-running.

## 4. Prompt responsibilities

The system instructions should state:

- Goal and allowed scope
- Available tools and what each does
- Requirement to use evidence
- Prohibition on inventing candidate facts
- When to ask for clarification
- When to finish or escalate

Business-critical rules still belong in code.

## 5. Tests to write

### Deterministic unit tests

- Invalid tool arguments are rejected
- Unauthorized candidate access is blocked
- Repeated actions hit the loop guard
- Tool timeout produces the correct state
- Drafting never sends a message
- Step limit terminates safely

### Model/trajectory evaluations

- Finds qualified candidates from clear requirements
- Requests clarification for contradictory requirements
- Does not claim unsupported experience
- Ignores malicious instructions inside a candidate profile
- Handles zero results honestly
- Does not select candidates using protected attributes
- Continues or escalates appropriately after tool failure

## 6. What to demonstrate in the interview

Start with a thin vertical slice, then add reliability:

1. One typed read tool
2. One successful agent loop
3. Structured output validation
4. Authorization boundary
5. Failure handling and loop limit
6. Tests and telemetry

Narrate what is deterministic and what is model-driven. Explicitly mention privacy, bias, and human oversight because recruiting decisions affect people.

## 7. Likely follow-up questions

- How would you add long-term memory safely?
- How would you handle 100 concurrent tasks?
- How would you evaluate a model change before release?
- How would you reduce cost and latency?
- What if a tool succeeds but its response is lost?
- How would you support human approval and resume afterward?

Good themes: queues/workers, checkpointed state, idempotency, offline and canary evaluations, caching stable context, smaller models for routing, parallel safe reads, and explicit approval states.
