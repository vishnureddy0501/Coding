# 3. Common Java Bugs You Must Recognize

## 1. NullPointerException

```java
String city = profile.getCity();
return city.toUpperCase(); // city may be null
```

Trace why `city` is absent. Possible correct fixes include input validation, a meaningful default, an Optional return, or correcting the data mapping. A random null check may only hide the issue.

## 2. String comparison

```java
if (status == "ACTIVE") { ... }       // wrong
if ("ACTIVE".equals(status)) { ... }  // correct and null-safe
```

`==` asks whether two references point to the same object. `.equals()` asks whether their values are equal.

## 3. Off-by-one errors

```java
for (int i = 0; i <= list.size(); i++) { // wrong: last i equals size
    System.out.println(list.get(i));
}
```

Valid List indexes are `0` through `size - 1`, so use `i < list.size()`.

## 4. Integer division

```java
double average = total / count;          // integer division happens first
double average = (double) total / count; // correct
```

Also guard against `count == 0`.

## 5. Integer overflow

```java
long milliseconds = seconds * 1000;  // multiplication may overflow as int first
long milliseconds = seconds * 1000L; // long arithmetic
```

## 6. Collection modification during iteration

```java
for (String value : values) {
    if (value.isBlank()) {
        values.remove(value); // often ConcurrentModificationException
    }
}

values.removeIf(String::isBlank); // suitable fix
```

## 7. Missing `equals` and `hashCode`

HashMap and HashSet use both. If domain objects should compare by value, implement both consistently. In modern Java, a `record` can provide value semantics:

```java
record CandidateId(String value) {}
```

## 8. Mutable shared state

```java
class Counter {
    private int value;
    void increment() { value++; } // read-modify-write; unsafe concurrently
}
```

`value++` is not atomic. Depending on the requirement, use synchronization, `AtomicInteger`, or remove shared mutable state.

## 9. Broad or swallowed exception

```java
try {
    save(candidate);
} catch (Exception ignored) {
    return true; // reports success after failure
}
```

Catch only what you can handle. Preserve context and cause when translating exceptions.

## 10. `Optional.get()` without checking

```java
Candidate value = repository.findById(id).get(); // NoSuchElementException
```

Choose behavior explicitly: `orElse`, `orElseThrow`, or a conditional branch.

## 11. Time and units

Look for seconds versus milliseconds, local time versus UTC, incorrect date format, and inclusive/exclusive boundaries. Prefer `java.time` types (`Instant`, `LocalDate`, `ZonedDateTime`) rather than manual arithmetic.

## 12. Incorrect Map assumptions

`map.get(key)` returns null when the key is absent, and it can also return null for a key explicitly mapped to null. Use `containsKey` if that distinction matters. Normalize keys at a clear input boundary when case or whitespace should be ignored.

## 13. Resource leaks

Files, streams, database connections, and HTTP responses must be closed. Use try-with-resources:

```java
try (BufferedReader reader = Files.newBufferedReader(path)) {
    return reader.readLine();
}
```

## 14. Bad retry logic

Never retry every exception immediately and forever. Define retryable failures, a maximum attempt count, backoff with jitter, timeout, observability, and idempotency for repeated writes.

## Rapid symptom map

| Symptom | First suspects |
|---|---|
| NullPointerException | Missing input, map lookup, uninitialized field |
| IndexOutOfBoundsException | Loop boundary, empty list, wrong page offset |
| NumberFormatException | Whitespace, empty input, unexpected format |
| ConcurrentModificationException | Removing while using for-each |
| Wrong branch | String `==`, boolean precedence, wrong enum/status |
| Intermittent failure | Race, shared state, time, test dependency |
| Test passes alone, fails in suite | Static state, order dependence, leaked resource |
| Slow request | Repeated I/O, N+1 query, lock contention, missing index |
