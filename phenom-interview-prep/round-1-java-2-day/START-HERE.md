# Round 1: Two-Day Java Debugging Bootcamp

This is an emergency preparation plan for someone who is new to Java. It does **not** try to make you a complete Java developer in two days. It teaches the smallest useful Java subset and a disciplined debugging method.

## Your priority

The interviewer is unlikely to expect perfect syntax if they know your background. They will care about whether you can:

1. Run unfamiliar code and reproduce a failure.
2. Read the exception and stack trace.
3. Find the incorrect state or control flow.
4. Make a small, justified fix.
5. verify the fix with tests and edge cases.
6. Explain your reasoning aloud.

## Before studying

This computer already has Java 21. Verify it with:

```bash
java -version
javac -version
```

Run every command from this directory:

```bash
cd /Users/aviso/Desktop/Coding/phenom-interview-prep/round-1-java-2-day
```

## Exact two-day schedule

### Day 1 — Java survival skills (8–10 hours)

| Time | Work |
|---|---|
| 0:00–0:30 | Read this file and set up IntelliJ or VS Code |
| 0:30–2:30 | Study `01-java-survival.md`; type and run every example |
| 2:30–3:30 | Study `01A-java-collections.md`, focusing on List, Set, and Map |
| 3:00–3:30 | Break |
| 3:30–5:30 | Study `02-debugging-java.md` |
| 5:30–6:30 | Meal/break |
| 6:30–8:30 | Complete Labs 1–3 without reading solutions |
| 8:30–9:00 | Review the cheat sheet and write a mistake log |

### Day 2 — Interview debugging (8–10 hours)

| Time | Work |
|---|---|
| 0:00–2:00 | Study `03-common-java-bugs.md` |
| 2:00–4:00 | Complete Labs 4–5 and redo one failed lab |
| 4:00–4:30 | Break |
| 4:30–5:30 | Study `04-interview-playbook.md` |
| 5:30–7:00 | Mock 1: choose a lab, reset it, solve while speaking |
| 7:00–8:00 | Meal/break |
| 8:00–9:30 | Mock 2: ask someone to introduce a small bug into a lab |
| 9:30–10:00 | Review `CHEAT-SHEET.md`; stop and sleep properly |

Do not spend these two days learning advanced Spring, JVM internals, design patterns, or every Java collection. They have lower value for this immediate round.

## Run the labs

Compile all labs:

```bash
javac -d out labs/*.java
```

Run one lab:

```bash
java -cp out Lab01NullProfile
```

Each lab initially fails or prints an incorrect result. Read `labs/README.md` before opening `SOLUTIONS.md`.

## Course order

1. [Java Survival Guide](01-java-survival.md)
2. [Java Collections](01A-java-collections.md)
3. [Debugging Java](02-debugging-java.md)
4. [Common Java Bugs](03-common-java-bugs.md)
5. [Interview Playbook](04-interview-playbook.md)
6. [One-page Cheat Sheet](CHEAT-SHEET.md)
7. [Practice Labs](labs/README.md)

## What to say if Java is unfamiliar

Do not pretend to have deep Java experience. Say:

> “Java is not my primary language, so I may occasionally verify syntax, but I’ll use the compiler, stack trace, debugger, and tests to investigate systematically.”

Then work calmly. Good debugging behavior is more valuable than bluffing.
