# Java Collections — Clear Interview Guide

Java collections store groups of objects. The four interfaces you should understand first are:

```text
Collection
├── List   → ordered values; duplicates allowed
├── Set    → unique values
└── Queue  → values waiting to be processed

Map        → keys mapped to values (separate from Collection)
```

The interface describes the behavior you need. The implementation describes how Java provides that behavior.

```java
List<String> names = new ArrayList<>();
//   interface             implementation
```

Prefer declaring the interface (`List`) so you can change the implementation later.

## 1. List

A `List` is an ordered sequence. It permits duplicates and supports index-based access.

```java
import java.util.ArrayList;
import java.util.List;

List<String> skills = new ArrayList<>();
skills.add("Java");
skills.add("SQL");
skills.add("Java");

System.out.println(skills);        // [Java, SQL, Java]
System.out.println(skills.get(0)); // Java
System.out.println(skills.size()); // 3
```

Indexes begin at `0`. The final valid index is `size() - 1`.

### Common List operations

```java
skills.add("DSA");             // append
skills.add(1, "Spring");       // insert at index 1
String value = skills.get(0);   // read
skills.set(0, "Core Java");    // replace
skills.remove(0);               // remove by index
skills.remove("Java");         // remove first matching value
boolean found = skills.contains("SQL");
int count = skills.size();
boolean empty = skills.isEmpty();
```

Be careful with `List<Integer>`:

```java
List<Integer> numbers = new ArrayList<>(List.of(10, 20, 30));
numbers.remove(1);                  // removes index 1: value 20
numbers.remove(Integer.valueOf(1)); // removes the value 1 if present
```

### ArrayList

`ArrayList` is the default List choice. Internally it uses a resizable array.

- Fast indexed reads: approximately `O(1)`
- Fast append on average: approximately `O(1)`
- Inserting/removing near the beginning: `O(n)` because elements shift
- Preserves insertion order
- Allows duplicates and null

### LinkedList

`LinkedList` stores nodes connected to neighboring nodes. It implements both `List` and `Deque`.

- Accessing index `i`: `O(n)`
- Adding/removing at known ends: `O(1)`
- Often uses more memory than ArrayList

Do not automatically choose LinkedList for frequent removal. Java must first find the indexed element, which is `O(n)`. For most ordinary lists, use ArrayList.

## 2. Set

A `Set` stores unique elements. It has no index-based `get` operation.

```java
import java.util.HashSet;
import java.util.Set;

Set<String> skills = new HashSet<>();
skills.add("Java");
skills.add("SQL");
boolean added = skills.add("Java"); // false: already present

System.out.println(skills.size());  // 2
System.out.println(skills.contains("SQL")); // true
```

Use a Set for membership checks, deduplication, or rules such as “a user can have each permission only once.”

### HashSet

- Fast add, remove, and contains on average: approximately `O(1)`
- Does not guarantee iteration order
- Uses `hashCode()` and `equals()`

### LinkedHashSet

- Preserves insertion order
- Similar membership behavior to HashSet
- Uses extra memory to retain order

### TreeSet

- Keeps elements sorted
- Add, remove, and contains: `O(log n)`
- Elements must be comparable or supplied with a `Comparator`

```java
Set<Integer> scores = new java.util.TreeSet<>();
scores.add(90);
scores.add(70);
scores.add(80);
System.out.println(scores); // [70, 80, 90]
```

## 3. Map

A `Map<K, V>` associates each unique key with a value. Keys are unique; values may repeat.

```java
import java.util.HashMap;
import java.util.Map;

Map<Integer, String> candidateNames = new HashMap<>();
candidateNames.put(101, "Asha");
candidateNames.put(102, "Ravi");

String name = candidateNames.get(101); // Asha
String missing = candidateNames.get(999); // null
```

Here, `Integer` is the key type and `String` is the value type.

### Common Map operations

```java
candidateNames.put(103, "Maya");
candidateNames.putIfAbsent(103, "Different name");
String value = candidateNames.get(103); // null if key is absent
String safe = candidateNames.getOrDefault(999, "Unknown");
boolean hasKey = candidateNames.containsKey(103);
boolean hasValue = candidateNames.containsValue("Maya");
candidateNames.remove(103);
int size = candidateNames.size();
```

`put` replaces the old value for an existing key:

```java
Map<String, Integer> scores = new HashMap<>();
scores.put("Asha", 80);
scores.put("Asha", 95);
System.out.println(scores.get("Asha")); // 95
```

### HashMap

- Fast lookup, insertion, and removal on average: approximately `O(1)`
- Does not guarantee iteration order
- Allows one null key and null values
- Not safe for unsynchronized concurrent mutation

### LinkedHashMap

- Preserves insertion order
- Useful when stable iteration order matters
- Can also support access-order behavior for cache implementations

### TreeMap

- Keeps keys sorted
- Lookup, insertion, and removal: `O(log n)`
- Keys must be comparable or supplied with a Comparator

### Iterating through a Map

When you need both key and value, iterate over entries:

```java
for (Map.Entry<Integer, String> entry : candidateNames.entrySet()) {
    System.out.println(entry.getKey() + " -> " + entry.getValue());
}
```

Other views:

```java
map.keySet();  // all keys
map.values();  // all values
map.entrySet();// key-value pairs
```

## 4. Queue and Deque

A Queue normally processes elements in first-in, first-out order: FIFO.

```java
import java.util.ArrayDeque;
import java.util.Queue;

Queue<String> jobs = new ArrayDeque<>();
jobs.offer("job-1");
jobs.offer("job-2");

System.out.println(jobs.peek()); // job-1; does not remove
System.out.println(jobs.poll()); // job-1; removes
System.out.println(jobs.poll()); // job-2
System.out.println(jobs.poll()); // null: empty
```

Prefer `offer`, `peek`, and `poll` when an empty/full condition should return a special result. `add`, `element`, and `remove` can throw exceptions for those conditions.

A `Deque` is a double-ended queue. It can add/remove at both ends and can act as a stack.

```java
import java.util.ArrayDeque;
import java.util.Deque;

Deque<String> stack = new ArrayDeque<>();
stack.push("first");
stack.push("second");
System.out.println(stack.pop()); // second: LIFO
```

Prefer `ArrayDeque` over the old `Stack` class for stack behavior.

## 5. Choosing the right collection

| Requirement | Typical choice |
|---|---|
| Ordered values, duplicates allowed | `ArrayList` |
| Fast membership and unique values | `HashSet` |
| Unique values in insertion order | `LinkedHashSet` |
| Unique values sorted | `TreeSet` |
| Key-to-value lookup | `HashMap` |
| Key-to-value lookup in insertion order | `LinkedHashMap` |
| Sorted keys | `TreeMap` |
| FIFO processing | `ArrayDeque` as `Queue` |
| Stack/LIFO processing | `ArrayDeque` as `Deque` |
| Thread-safe shared map | `ConcurrentHashMap` |

Interview answer pattern:

> “I need fast membership checks and duplicates are not useful, so I would use a HashSet. I do not need a predictable iteration order.”

State the requirement and trade-off, not only the class name.

## 6. `equals()` and `hashCode()`

HashMap and HashSet depend on both methods.

```java
class Candidate {
    private final int id;

    Candidate(int id) {
        this.id = id;
    }
}
```

Without value-based `equals` and `hashCode`, these are different objects:

```java
Set<Candidate> candidates = new HashSet<>();
candidates.add(new Candidate(7));
candidates.add(new Candidate(7));
System.out.println(candidates.size()); // 2
```

If identity should be based on `id`, implement both methods or use a record:

```java
record Candidate(int id) {}
```

Now two `Candidate(7)` records are equal.

The contract is critical:

- Equal objects must have equal hash codes.
- Unequal objects may have the same hash code.
- Fields used in hashing should not change while the object is a HashMap key or HashSet member.

### Dangerous mutable key

```java
Set<List<String>> set = new HashSet<>();
List<String> key = new ArrayList<>(List.of("Java"));
set.add(key);
key.add("SQL"); // changes the key's hash code
System.out.println(set.contains(key)); // may be false
```

Prefer immutable keys.

## 7. Iteration and safe removal

### For-each loop

```java
for (String skill : skills) {
    System.out.println(skill);
}
```

Do not structurally modify an ordinary collection inside a for-each loop:

```java
for (String skill : skills) {
    if (skill.isBlank()) {
        skills.remove(skill); // may throw ConcurrentModificationException
    }
}
```

Safe choices:

```java
skills.removeIf(String::isBlank);
```

or explicitly use the iterator:

```java
var iterator = skills.iterator();
while (iterator.hasNext()) {
    if (iterator.next().isBlank()) {
        iterator.remove();
    }
}
```

`ConcurrentModificationException` does not necessarily mean multiple threads. It often means one thread modified a collection while iterating through it incorrectly.

## 8. Mutable versus unmodifiable collections

These factory methods create unmodifiable collections:

```java
List<String> fixed = List.of("Java", "SQL");
fixed.add("DSA"); // UnsupportedOperationException
```

Create a mutable copy when modification is required:

```java
List<String> mutable = new ArrayList<>(List.of("Java", "SQL"));
mutable.add("DSA");
```

`Arrays.asList(...)` creates a fixed-size view backed by an array. You can replace elements with `set`, but cannot change its size with `add` or `remove`.

## 9. Null behavior

Null rules vary:

- ArrayList and HashSet permit null.
- HashMap permits one null key and null values.
- ArrayDeque does not permit null.
- TreeSet/TreeMap generally cannot naturally compare null.
- `List.of`, `Set.of`, and `Map.of` reject null.

A `Map.get(key)` result of null can mean either “key missing” or “key mapped to null.” Use `containsKey` if the distinction matters.

## 10. Sorting collections

```java
List<Integer> scores = new ArrayList<>(List.of(90, 70, 80));
scores.sort(Integer::compareTo);
System.out.println(scores); // [70, 80, 90]
```

Custom ordering:

```java
record Candidate(String name) {}

List<Candidate> candidates = new ArrayList<>();
candidates.sort(java.util.Comparator.comparing(Candidate::name));
```

For descending order:

```java
scores.sort(java.util.Comparator.reverseOrder());
```

Sorting a List is usually `O(n log n)`.

## 11. Useful collection patterns

### Count frequencies

```java
Map<String, Integer> counts = new HashMap<>();
for (String skill : skills) {
    counts.put(skill, counts.getOrDefault(skill, 0) + 1);
}
```

### Remove duplicates while preserving order

```java
List<String> unique = new ArrayList<>(new LinkedHashSet<>(skills));
```

### Group values by key

```java
Map<String, List<String>> candidatesByCity = new HashMap<>();
candidatesByCity
        .computeIfAbsent("Hyderabad", ignored -> new ArrayList<>())
        .add("Asha");
```

### Queue-based processing

```java
Queue<String> pending = new ArrayDeque<>();
pending.offer("task-1");

while (!pending.isEmpty()) {
    String task = pending.poll();
    process(task);
}
```

## 12. Concurrency warning

ArrayList, HashSet, and HashMap are not safe for multiple threads to mutate without coordination.

For a shared concurrent map:

```java
import java.util.concurrent.ConcurrentHashMap;

Map<String, Integer> counts = new ConcurrentHashMap<>();
counts.merge("Java", 1, Integer::sum);
```

Choosing a concurrent collection does not make a multi-step business operation automatically atomic. Understand which whole operation must be protected.

## 13. Debugging checklist for collections

When collection code fails, check:

1. Is the collection itself null?
2. Can it contain null elements?
3. Is an index within `0` and `size() - 1`?
4. Is the collection mutable or created with `List.of`?
5. Is code modifying it during iteration?
6. Does a HashSet/HashMap key implement stable `equals` and `hashCode`?
7. Did `Map.get` return null for a missing key?
8. Is iteration order being assumed from HashMap/HashSet?
9. Is shared mutable state accessed concurrently?
10. Is a method unintentionally modifying the caller's collection?

## 14. Complexity summary

These are typical/average costs, not universal guarantees:

| Operation | ArrayList | HashSet | HashMap | TreeSet/TreeMap |
|---|---:|---:|---:|---:|
| Indexed get | `O(1)` | N/A | N/A | N/A |
| Search by value | `O(n)` | `O(1)` | `O(n)` | `O(log n)` for set element/key |
| Lookup by key | N/A | N/A | `O(1)` | `O(log n)` |
| Add/put | amortized `O(1)` at end | `O(1)` | `O(1)` | `O(log n)` |
| Remove by value/key | `O(n)` | `O(1)` | `O(1)` | `O(log n)` |

## Interview checkpoint

Answer these without reading:

1. Why would you use a Set instead of a List?
2. What happens when HashMap `put` receives an existing key?
3. Why can removing inside a for-each loop fail?
4. What is the difference between HashMap and TreeMap?
5. Why must equal objects have equal hash codes?
6. Why should HashMap keys usually be immutable?
7. What is the difference between `poll()` and `remove()` on a Queue?
8. Why is ArrayList normally preferred over LinkedList?
9. How do you remove duplicate values while preserving order?
10. Why should you not rely on HashMap iteration order?

If you can explain these answers and recognize the associated bugs, your collection knowledge is sufficient for the immediate debugging round.

## VS Code practice snippets

All commonly used collection snippets are stored in the root VS Code workspace:

    /Users/aviso/Desktop/Coding/.vscode/java-collections.code-snippets

Open the `/Users/aviso/Desktop/Coding` directory in VS Code. Then open a Java file, type a prefix such as `java-list-insert`, choose the suggestion, and press Tab to move through its placeholders.
