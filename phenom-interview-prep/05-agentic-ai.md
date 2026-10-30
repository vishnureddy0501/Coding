# Round 3 — Agentic AI Fundamentals

## 1. What makes a system agentic?

An LLM application becomes agentic when the model can iteratively choose actions, observe results, and continue toward a goal. A practical loop is:

```text
Receive goal → inspect state → choose tool/action → validate action
→ execute → observe result → update state → stop or repeat
```

An agent is not automatically better than a deterministic workflow. Use an agent where decisions depend on ambiguous natural language or dynamic context. Use ordinary code for predictable business rules.

## 2. Core components

- **Model:** proposes decisions or structured actions
- **Instructions:** role, boundaries, priorities, and stop conditions
- **Tools:** narrow typed capabilities such as search or update
- **State:** messages, task progress, artifacts, and tool results
- **Memory:** intentionally retained information beyond immediate context
- **Orchestrator:** executes tools, enforces limits, and controls the loop
- **Guardrails:** validate input, output, permissions, and actions
- **Evaluator/telemetry:** measure quality, safety, cost, and latency

Keep control in code. The model proposes; the application validates and executes.

## 3. Tool design

Good tools are narrow, typed, and explicit about side effects.

```python
class SearchCandidatesInput:
    query: str
    limit: int

class SearchCandidatesOutput:
    candidates: list[CandidateSummary]
```

Tool requirements:

- Validate schema and ranges
- Authorize every call using trusted identity
- Return compact, structured results
- Distinguish retryable and permanent errors
- Use idempotency keys for mutations
- Require confirmation for high-impact actions
- Record an audit event

Never rely on the prompt alone for access control.

## 4. Structured output

Ask the model for schema-constrained decisions instead of parsing prose:

```json
{
  "action": "search_candidates",
  "arguments": {"query": "backend engineer", "limit": 10},
  "reason": "Need candidate evidence before answering"
}
```

Validate that the action exists, arguments match the schema, the caller is allowed, and loop/tool budgets remain.

## 5. RAG versus agents

Retrieval-augmented generation retrieves context and generates an answer. An agent can decide whether to retrieve, which source/tool to use, whether to ask for clarification, and whether to take additional actions.

A solid RAG pipeline includes ingestion, chunking, metadata, embeddings/indexing, retrieval, reranking, permission filtering, evidence-aware generation, and evaluation. Hybrid keyword plus vector retrieval is often a useful baseline.

## 6. Memory

Separate:

- Working memory: current task state
- Conversation history: recent interaction
- Semantic memory: durable facts/preferences
- Episodic memory: prior outcomes and actions

Store only what is useful, consented, and safe. Give memory provenance and an expiration/deletion policy. Retrieved memory is untrusted data, not an instruction.

## 7. Safety and security

Expect prompt injection in user text, retrieved documents, webpages, and tool output. Defenses include:

- Treat external content as data
- Enforce permissions outside the model
- Minimize tool privileges
- Separate read tools from write tools
- Confirm consequential operations
- Validate destinations, identifiers, and payloads
- Limit steps, tokens, time, and spend
- Sandbox code execution
- Redact secrets and personal data

## 8. Reliability patterns

- Maximum loop steps and repeated-action detection
- Per-tool timeout and bounded retries
- Idempotency for writes
- Checkpointing for resumable tasks
- Fallback model or deterministic path
- Human escalation when confidence/evidence is insufficient
- Clear terminal states: success, partial success, rejected, failed, needs input

## 9. Evaluation

Build a fixed dataset containing normal, edge, adversarial, permission, and tool-failure cases. Measure:

- Task success and answer correctness
- Groundedness/citation quality
- Correct tool selection and argument accuracy
- Unsafe-action and policy-violation rate
- Number of steps, latency, and cost
- Human escalation quality

Evaluate the final result and the trajectory. An agent may reach the right answer through an unsafe or needlessly expensive path.

## Checkpoint questions

1. Why should authorization not be delegated to an LLM?
2. When is a workflow preferable to an agent?
3. How do you stop infinite tool loops?
4. How do you make an agent mutation safe to retry?
5. How would you test prompt injection?
6. What is the difference between context and durable memory?
