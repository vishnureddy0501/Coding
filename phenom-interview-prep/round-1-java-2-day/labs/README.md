# Offline Debugging Labs

Compile once:

```bash
cd /Users/aviso/Desktop/Coding/phenom-interview-prep/round-1-java-2-day
javac -d out labs/*.java
```

Run individually:

```bash
java -cp out Lab01NullProfile
java -cp out Lab02StatusComparison
java -cp out Lab03AverageScore
java -cp out Lab04RemoveInvalid
java -cp out Lab05CacheKey
```

## Rules

For each lab:

1. Run it before opening its source.
2. Record expected and actual behavior.
3. Read the failure carefully.
4. State one hypothesis aloud.
5. Test it with a debugger or targeted output.
6. Make the smallest fix.
7. Run it again.
8. Explain the cause and why the fix works.

The files contain deliberate bugs. Successful compilation does not mean correct behavior. Only read [SOLUTIONS.md](SOLUTIONS.md) after attempting all five.

## Goals

| Lab | Main concept | Target time |
|---|---|---|
| 1 | Null and stack trace | 15 min |
| 2 | String equality | 10 min |
| 3 | Integer division and empty input | 20 min |
| 4 | Mutation during iteration | 20 min |
| 5 | Cache-key correctness/security | 30 min |
