# Coding and Debugging Practice

Use JavaScript or Python. Confirm the language before starting.

## Interview method

1. Restate the problem.
2. Ask about inputs, outputs, and edge cases.
3. Walk through one example.
4. Explain the simple approach, then improve it.
5. Write readable code.
6. Test normal and edge cases aloud.
7. State time and space complexity.

## Highest-priority problems

### 1. Password validator

Check length, uppercase, lowercase, digit, and any extra rule given by the interviewer.

### 2. Sort 0s, 1s, and 2s

- Simple answer: count each value and rebuild the array.
- Optimized answer: three pointers—the Dutch National Flag algorithm.

### 3. Longest substring without repeating characters

- Use a sliding window.
- Store the last index of each character.
- Move the left pointer past a repeated character.

### 4. Balanced brackets

- Push opening brackets onto a stack.
- For a closing bracket, check the top.
- The stack must be empty at the end.

### 5. First non-repeating character

- First pass: build a frequency map.
- Second pass: return the first character with count `1`.

### 6. Two Sum

- Store each visited value and index in a map.
- For each number, look for `target - number`.

### 7. Longest consecutive sequence

- Put values in a set.
- Start counting only when `value - 1` is absent.

## Debugging checklist

When code fails, check in this order:

1. Reproduce with the smallest input.
2. Read the exact error and stack trace.
3. Verify assumptions and input types.
4. Check null/undefined and boundary cases.
5. Check mutation and shared references.
6. Check async code for missing `await` or race conditions.
7. Check loops, indexes, and termination conditions.
8. Fix the root cause.
9. Add a test that would have caught it.

## Common JavaScript bugs to revise

- Comparing objects by reference instead of content
- Accidental string/number conversion
- `var` inside asynchronous loops
- Missing `await`
- Modifying an array while iterating over it
- Mutating component state directly
- Leaving event listeners or timers active
- Stale data inside closures or effects

## Common FastAPI bugs to revise

- Blocking database/network calls inside `async def`
- Missing request validation
- Returning database objects that do not match the response model
- Reusing an invalid database session
- Retrying a write without idempotency
- Returning `200` for every error
- Catching an exception without logging its cause

