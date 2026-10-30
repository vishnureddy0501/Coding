# 1. Java Survival Guide

## 1. How a Java program runs

A `.java` source file is compiled by `javac` into bytecode (`.class`). The JVM runs that bytecode.

```bash
javac Hello.java
java Hello
```

```java
public class Hello {
    public static void main(String[] args) {
        System.out.println("Hello");
    }
}
```

The public class name and filename must match: `Hello` lives in `Hello.java`. Java is case-sensitive.

## 2. Variables and types

```java
int count = 3;
long users = 10_000_000L;
double price = 12.5;
boolean active = true;
char grade = 'A';
String name = "Shivam";
```

Primitive types such as `int`, `long`, `double`, and `boolean` hold values. Objects such as `String`, `List`, and your own classes are accessed through references and may be `null`.

Java can infer a local type with `var`, but explicit types are easier while learning:

```java
var message = "hello"; // inferred as String
```

## 3. Conditions and loops

```java
if (count > 0) {
    System.out.println("positive");
} else {
    System.out.println("zero or negative");
}

for (int i = 0; i < names.size(); i++) {
    System.out.println(names.get(i));
}

for (String currentName : names) {
    System.out.println(currentName);
}

while (count > 0) {
    count--;
}
```

Common operators:

- Comparison: `==`, `!=`, `<`, `<=`, `>`, `>=`
- Boolean: `&&` (and), `||` (or), `!` (not)
- Arithmetic: `+`, `-`, `*`, `/`, `%`

## 4. Methods

```java
static int add(int left, int right) {
    return left + right;
}
```

`static` means the method belongs to the class rather than an instance. The return type is before the method name. `void` means no returned value.

## 5. Classes and objects

```java
class Candidate {
    private final String name;
    private int score;

    Candidate(String name, int score) {
        this.name = name;
        this.score = score;
    }

    String getName() {
        return name;
    }

    int getScore() {
        return score;
    }
}

Candidate candidate = new Candidate("Asha", 90);
System.out.println(candidate.getName());
```

- A constructor creates an object.
- `this.name` refers to the current object's field.
- `private` hides implementation details.
- `final` prevents a variable from being assigned again. It does not automatically make the referenced object immutable.

## 6. The collections you need

```java
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

List<String> names = new ArrayList<>();
names.add("Asha");
String first = names.get(0);
int size = names.size();

Set<String> unique = new HashSet<>();
unique.add("Java");
boolean hasJava = unique.contains("Java");

Map<String, Integer> scores = new HashMap<>();
scores.put("Asha", 90);
int score = scores.getOrDefault("Asha", 0);
```

- `List`: ordered, duplicates allowed, index access
- `Set`: unique elements
- `Map`: key-to-value lookup

Generics such as `List<String>` say what type the collection contains.

## 7. Strings: the critical rule

Use `.equals()` to compare String contents:

```java
String status = new String("ACTIVE");

status == "ACTIVE"          // wrong: compares references
status.equals("ACTIVE")     // correct: compares content, but fails if status is null
"ACTIVE".equals(status)     // correct and null-safe
```

Strings are immutable. Methods such as `trim()` return a new String:

```java
String clean = input.trim();
```

## 8. Null and Optional

`null` means no object reference. Calling a method on it causes `NullPointerException`.

```java
if (candidate != null) {
    System.out.println(candidate.getName());
}
```

Do not blindly add null checks. Determine why the value is absent and whether absence is legal. `Optional<T>` is sometimes used for an intentionally absent return value:

```java
Optional<Candidate> candidate = findCandidate(id);
candidate.ifPresent(value -> System.out.println(value.getName()));
```

For this interview, understand `Optional`; do not force it everywhere.

## 9. Exceptions

```java
try {
    int value = Integer.parseInt(input);
} catch (NumberFormatException exception) {
    System.out.println("Invalid number: " + input);
}
```

- Checked exceptions must be caught or declared, for example some I/O exceptions.
- Unchecked exceptions extend `RuntimeException`, for example `NullPointerException` and `IllegalArgumentException`.
- Do not catch plain `Exception` unless you can genuinely handle every failure.
- Never use an empty catch block; it destroys diagnostic evidence.

## 10. Lambdas and streams: recognize them

```java
List<String> activeNames = candidates.stream()
        .filter(Candidate::isActive)
        .map(Candidate::getName)
        .toList();
```

Read it as: take candidates, keep active ones, convert each to a name, collect into a list. You do not need to master streams in two days. Convert complicated streams to an ordinary loop when debugging if permitted.

## 11. Tests

Production projects often use JUnit:

```java
@Test
void rejectsNegativeAge() {
    assertThrows(IllegalArgumentException.class, () -> register(-1));
}
```

The labs avoid external dependencies and use simple assertion helpers. The principle is the same: arrange input, perform an action, assert the result.

## Knowledge check

Explain aloud:

1. What is the difference between `==` and `.equals()` for Strings?
2. What causes a `NullPointerException`?
3. When would you choose List, Set, or Map?
4. What does `static` mean?
5. Why is an empty catch block dangerous?
