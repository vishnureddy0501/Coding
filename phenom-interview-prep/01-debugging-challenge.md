# Round 1 — Debugging Challenge (No Internet)

## 1. The debugging loop

Use this loop for almost every bug:

1. **Reproduce** — establish exact inputs, environment, and expected versus actual behavior.
2. **Reduce** — find the smallest failing case and narrow the responsible layer.
3. **Observe** — inspect errors, logs, state, control flow, and recent changes.
4. **Hypothesize** — state one falsifiable explanation.
5. **Test** — run the cheapest experiment that can disprove it.
6. **Fix the cause** — avoid merely hiding the symptom.
7. **Verify** — test the original failure, nearby edge cases, and regressions.
8. **Explain** — summarize cause, evidence, fix, and prevention.

A useful narration is: “The failure begins after X, so I am comparing the state before and after X. My current hypothesis is Y. If it is true, I expect Z.”

## 2. Read the failure before reading all the code

Start with:

- Exact error type and message
- First stack-frame belonging to application code
- Inputs and environment
- Whether failure is deterministic
- Expected result and source of that expectation

Read a stack trace from the failure upward until application code appears. The deepest application frame often shows where the bad state became visible, but the cause may have occurred earlier.

## 3. Classify the failure

Classification reduces the search space:

- **Syntax/build:** parsing, types, imports, dependencies
- **Runtime:** null access, index error, invalid cast, resource exhaustion
- **Logic:** code runs but produces a wrong result
- **State:** stale cache, mutation, initialization order, race condition
- **Integration:** API contract, serialization, authentication, timeout
- **Data:** malformed input, duplicates, encoding, schema mismatch
- **Performance:** excessive I/O, unbounded loops, N+1 queries, memory growth

## 4. Tools to know without internet

Be comfortable with your language’s:

- Test runner and running one test
- Debugger: breakpoint, step over, step into, watch expression
- Structured logging or temporary diagnostic output
- Compiler/type checker/linter
- REPL
- Git: `status`, `diff`, `log`, `show`, and `blame`
- Shell search: `rg`, file listing, process and port inspection

Do not randomly add prints everywhere. Place observations at boundaries: function entry, branch decisions, state mutations, I/O, and return values.

## 5. High-frequency bug patterns

### Boundary errors

Check empty inputs, one element, first/last index, inclusive versus exclusive limits, and pagination offsets.

```python
# Bug: misses the final valid starting position.
for i in range(0, len(text) - len(pattern)):
    ...

# Fix
for i in range(0, len(text) - len(pattern) + 1):
    ...
```

### Mutation and shared state

Look for mutable defaults, global state, shallow copies, collections modified during iteration, and objects reused between requests.

```python
# Bug: the same list is reused across calls.
def add_tag(tag, tags=[]):
    tags.append(tag)
    return tags

def add_tag(tag, tags=None):
    tags = [] if tags is None else tags
    tags.append(tag)
    return tags
```

### Boolean logic

Translate complex conditions into small named predicates. Check operator precedence, negation, short-circuiting, and `and` versus `or`.

### Null and error handling

Trace where invalid state first entered the system. A null check may prevent a crash while leaving the underlying data-contract bug intact.

### Concurrency

Suspect concurrency when failures are intermittent or sensitive to timing. Look for unsynchronized read-modify-write operations, non-atomic counters, deadlocks, lost updates, and unsafe shared objects.

### Time and data representation

Check time zones, daylight-saving transitions, seconds versus milliseconds, floating-point equality, character encoding, and locale-sensitive parsing.

## 6. Debugging integrations

At each network or database boundary inspect:

- Request method, URL, headers, and safe portions of the body
- Status code and response schema
- Timeout and retry behavior
- Idempotency expectations
- Database query parameters and transaction boundaries
- Whether errors are swallowed or incorrectly converted

Never log passwords, tokens, personal data, or complete sensitive payloads.

## 7. Performance debugging

Measure before optimizing. Separate CPU, memory, database, network, and lock contention. Useful questions:

- Did latency rise at the same time as traffic or data size?
- Is one operation repeated inside a loop?
- Is work sequential that could safely be batched?
- Are indexes aligned with filters and sort order?
- Is a cache helping, or serving stale data?

State complexity precisely. For example, two nested loops are not automatically `O(n²)` if each pointer advances only once overall.

## 8. How to communicate during the round

Use short evidence-based updates:

- “I can reproduce it with an empty list; a non-empty list passes.”
- “The exception is thrown here, but the invalid value originates in the parser.”
- “Before editing, I’ll add a regression test that captures the failure.”
- “The focused test passes; now I’m running adjacent tests.”

Avoid silent coding, shotgun edits, and claiming certainty without evidence.

## 9. Interview checkpoint

You should be able to answer:

1. How do you debug a failure that occurs only in production?
2. How do you investigate a flaky test?
3. When is logging better than a debugger?
4. How do you distinguish a symptom from the root cause?
5. What do you verify after a fix?

Strong answer structure: reproduce or gather evidence, narrow by boundaries, compare healthy and failing cases, test one hypothesis at a time, add a regression test, then improve observability if needed.
