# Git Revert vs Git Reset

Both commands undo changes, but they work differently.

> Simple rule: **pushed or shared commit → revert**. **Local and unpushed commit → reset**.

## Example

Assume your feature branch has three commits:

```text
A → B → C
```

Commit `C` introduced a bug, and you want to undo it.

## Git revert

```bash
git revert <commit-id-of-C>
```

`git revert` keeps commit `C` and creates a new commit `D` that reverses its changes.

```text
A → B → C → D
            undo C
```

### Why use revert?

- our older commits stays as it is and new commit added for revert.
- we can use it for middle Commits also.

## Git reset

```bash
git reset <commit-id-of-B>
```

`git reset` moves the current branch pointer from `C` back to `B`. Commit `C` is no longer part of that branch's visible history.

```text
Before: A → B → C
After:  A → B
```

### Why use reset?

- It can clean up local commits before pushing them.
- Avoid it on commits already shared with your team.