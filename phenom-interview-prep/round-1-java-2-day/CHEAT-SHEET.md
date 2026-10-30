# Java Debugging Cheat Sheet

## Commands

```bash
javac -d out labs/*.java
java -cp out Lab01NullProfile
rg "searchText" .
git status
git diff
```

## Java essentials

```java
"ACTIVE".equals(status)             // null-safe content comparison
list.size()                         // collection size
list.get(i)                         // valid when 0 <= i < size
map.getOrDefault(key, fallback)
set.contains(value)
values.removeIf(String::isBlank)
Objects.equals(left, right)          // null-safe object equality
(double) total / count              // avoid integer division
seconds * 1000L                     // force long arithmetic
```

## Stack trace

1. Read exception type and message.
2. Find first frame in application code.
3. Inspect that line and its inputs.
4. Trace invalid state backward to its origin.

## Debug loop

```text
Reproduce → Read → Reduce → Hypothesize → Test → Fix → Verify → Explain
```

## Edge cases

```text
null | empty | one item | first/last | duplicates | negative | zero
whitespace | case | large value | concurrent call | dependency failure
```

## Final explanation

```text
Cause:
Evidence:
Fix:
Regression test:
Other cases checked:
Remaining risk:
```
