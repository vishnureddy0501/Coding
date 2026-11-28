# Git Bisect

## What is it?

`git bisect` helps find the commit that introduced a bug.

It uses binary search. Instead of checking every commit, Git repeatedly selects a commit near the middle.

```text
Known good                                  Bug exists
C1 → C2 → C3 → C4 → C5 → C6 → C7 → C8
                    ↑
              Git checks here first
```

## Do we use it regularly?

Usually, no. If a test already covers the issue, CI should detect it when the bad commit is introduced.

`git bisect` is useful when:

- the bug is discovered much later;
- no test covered it earlier;
- many commits were added after the last working version;
- you do not know which commit caused the problem.

## How does it work?

### 1. Start bisect

```bash
git bisect start
```

### 2. Mark the current broken commit

```bash
git bisect bad
```

### 3. Mark an older working commit

```bash
git bisect good <working-commit-id>
```

Git now checks out a commit near the middle.

### 4. Test that commit

Run the application or the test that reproduces the issue.

```bash
git bisect good  # bug is not present
git bisect bad   # bug is present
```

Git keeps narrowing the range until it finds the first bad commit.

### 5. Finish

```bash
git bisect reset
```

This returns you to your original branch.

## Run it automatically

If you have a reliable test for the bug, Git can run it for every selected commit:

```bash
git bisect run npm test
```

The test must:

- return success when the commit is good;
- return failure when the commit is bad.

## Simple example

Suppose the application worked at `C1` but is broken at `C8`.

```text
Check C4 → bad
Check C2 → good
Check C3 → bad

Result: C3 is the first bad commit
```

Git checks only a few commits instead of testing all eight.

## Interview answer

> `git bisect` uses binary search to find the commit that introduced a bug. We mark one commit as good and another as bad, then test the middle commits until Git identifies the first bad commit. It is mainly useful when a regression is discovered after many commits.
