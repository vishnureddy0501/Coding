# 4. Round 1 Interview Playbook

## First five minutes

Ask or establish:

- How do I run the tests?
- What behavior is expected?
- May I use the IDE debugger and local documentation?
- Is the failure deterministic?
- Are all existing tests initially expected to pass except the target?

Then run the code before editing it.

## Your narration script

Use this naturally rather than reciting it:

```text
I’ll first reproduce the issue and capture the exact failure.
The exception is ____, and the first relevant application frame is ____.
The smallest failing case appears to be ____.
My current hypothesis is ____ because ____.
If that is correct, this experiment should show ____.
The evidence confirms/rejects the hypothesis.
I’ll make the smallest fix at ____ and add a regression test.
The original case and related edge cases now ____.
```

## When you do not know Java syntax

Say what you intend in plain language and use compiler feedback:

> “I want a null-safe content comparison here. In Java that is `CONSTANT.equals(value)`.”

> “I know the collection should remove matching values through its iterator or `removeIf`; I’ll use `removeIf` for clarity.”

Syntax uncertainty is recoverable. Random behavior without reasoning is more damaging.

## Bug-fix quality checklist

Before announcing completion:

- Did I fix the source rather than mask the exception?
- Is the change limited to the broken behavior?
- Does the regression test fail before and pass after the fix?
- Did I test empty, null, first/last, and duplicate inputs where relevant?
- Could concurrency or shared state affect it?
- Did I preserve useful error information?
- Did I accidentally expose sensitive data in logs?

## Likely Java questions in a debugging discussion

### Why use `.equals()` instead of `==`?

For objects, `==` compares reference identity; `.equals()` compares logical equality when implemented appropriately.

### What is the difference between List, Set, and Map?

List preserves an ordered sequence and permits duplicates. Set represents uniqueness. Map retrieves values by keys.

### Checked versus unchecked exceptions?

Checked exceptions must be declared or caught. Unchecked exceptions usually represent programming errors or invalid runtime state. Catch only where recovery or useful translation is possible.

### Why can `value++` lose updates?

It is a read-modify-write sequence, not one atomic operation. Two threads can read the same old value and overwrite each other.

### How do you debug a production-only failure?

Do not attach speculative fixes first. Correlate logs/traces/metrics, compare environment and inputs, add safe targeted telemetry, reproduce from sanitized data, narrow by service boundaries, and validate with a regression test.

## 45-minute mock format

- 0–5: run, reproduce, and restate expected behavior
- 5–15: inspect stack trace and reduce the case
- 15–25: form/test hypotheses using debugger or output
- 25–35: implement a small fix and regression test
- 35–42: run related cases and inspect the diff
- 42–45: explain root cause, evidence, change, and residual risk

## Final rule

If forced to choose between finishing a rushed edit and clearly explaining a partially verified diagnosis, prefer the evidence-backed diagnosis. Never claim a fix is verified when you did not run it.
