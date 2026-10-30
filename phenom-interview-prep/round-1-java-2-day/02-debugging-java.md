# 2. Debugging Java

## The only debugging process to memorize

```text
Reproduce → Read → Reduce → Hypothesize → Test → Fix → Verify → Explain
```

### 1. Reproduce

Run the exact failing test or smallest input. Write down expected and actual behavior. If you cannot reproduce it, gather environment, timing, logs, and input differences instead of guessing.

### 2. Read

Read the exception name, message, and stack trace. Find the first frame from your application.

```text
Exception in thread "main" java.lang.NullPointerException:
Cannot invoke "String.length()" because "name" is null
    at Profile.displayName(Profile.java:18)
    at ProfileTest.main(ProfileTest.java:7)
```

This tells you:

- Failure type: `NullPointerException`
- Null variable: `name`
- Visible failure: `Profile.java`, line 18
- Caller: `ProfileTest.java`, line 7

Line 18 is where bad state became visible, not necessarily where it originated.

### 3. Reduce

Remove unrelated inputs or isolate one method. Compare:

- Passing versus failing input
- Before versus after a suspicious function
- Local versus test environment
- One request versus concurrent requests

### 4. Hypothesize

State a falsifiable theory:

> “I think the map lookup returns null because the input key contains trailing whitespace. If true, printing the key with delimiters and its length will reveal it.”

### 5. Test the theory

Run the cheapest experiment that can disprove the hypothesis. Change one variable at a time.

### 6. Fix the cause

Prefer a small correction at the boundary where invalid state enters. Avoid a broad catch or fallback that hides a contract violation.

### 7. Verify

Run:

- Original failing case
- Happy path
- Empty/null/boundary cases
- Related tests

### 8. Explain

Use this structure:

> “The failure occurred because ____. I proved it by ____. I changed ____ because ____. The regression test covers ____. A remaining risk is ____.”

## Compiler error versus runtime error versus logic bug

- **Compiler error:** program cannot compile; start at the first compiler error.
- **Runtime exception:** program starts and then fails; use stack trace and state.
- **Logic bug:** program finishes with a wrong answer; compare control flow and values against the specification.

## Command-line workflow

```bash
# Compile
javac -d out labs/*.java

# Run
java -cp out Lab01NullProfile

# Show changes
git diff

# Search code
rg "calculateScore" .
```

Useful temporary output:

```java
System.out.printf("id=[%s], length=%d%n", id, id == null ? -1 : id.length());
```

Log delimiters and types when whitespace or representation may matter. Remove noisy temporary output after diagnosing.

## IntelliJ debugger workflow

1. Put a breakpoint on the first application line in the stack trace.
2. Run in Debug mode.
3. Inspect local variables.
4. Use Step Over for the current method and Step Into for a suspicious call.
5. Add a conditional breakpoint when only one input fails.
6. Use Evaluate Expression to test a small condition without editing code.
7. Watch where a value changes from valid to invalid.

Do not step through the entire application from line one. Start near the observed failure and move toward the source of bad state.

## Maven and Gradle recognition

You may see either build tool:

```bash
# Maven
./mvnw test
./mvnw -Dtest=ProfileTest test

# Gradle
./gradlew test
./gradlew test --tests ProfileTest
```

Prefer the project wrapper (`mvnw` or `gradlew`) because it selects the intended tool version. With no internet, dependencies must already exist locally.

## How to behave when stuck

Return to facts:

1. What is the smallest failing input?
2. What is the last known correct value?
3. At which boundary does it become wrong?
4. What single experiment separates my two leading theories?

Do not make several speculative edits at once.
