# Lab Solutions

Read this only after attempting the labs.

## Lab 1

`Map.get(99)` returns null, then `name.toUpperCase()` throws `NullPointerException`. The expected contract says a missing candidate displays `UNKNOWN`.

```java
String name = NAMES.get(candidateId);
return name == null ? "UNKNOWN" : name.toUpperCase();
```

A larger production system might return Optional or a not-found error; the correct choice follows the contract.

## Lab 2

`==` compares String references, so a separately created String fails even with identical content.

```java
return "OPEN".equals(status);
```

Putting the constant first is null-safe.

## Lab 3

There are two bugs. Integer division turns `171 / 2` into `85` before conversion to double. Empty input divides by zero.

```java
if (scores.length == 0) return 0.0;
return (double) total / scores.length;
```

In a real requirement, empty input might instead throw `IllegalArgumentException`. Follow the specified contract.

## Lab 4

Removing from an ArrayList during a for-each iteration invalidates its iterator and causes `ConcurrentModificationException`.

```java
skills.removeIf(skill -> skill == null || skill.isBlank());
return skills;
```

Notice another API question: should the method mutate the caller's list or return a cleaned copy? Clarify the contract in a real interview.

## Lab 5

The response varies by both `userId` and `includePrivate`, but the cache key includes only `userId`. A public request can receive a cached private response. This is a correctness and security issue.

One possible correction is a composite key:

```java
record CacheKey(int userId, boolean includePrivate) {}

private static final Map<CacheKey, String> CACHE = new HashMap<>();
```

Then construct and use `new CacheKey(userId, includePrivate)` for lookup and storage. A safer production policy may be to avoid caching private representations or keep public/private caches separate.
