# 1. How Claude Code Works
https://www.youtube.com/watch?v=ZlDnsf_DOzg
## What is it?

Claude Code is Claude running **inside your project**.
Chat Claude only sees what you paste. Claude Code can do the work itself:

- read and search your files
- edit and create files
- run terminal commands (`npm test`, `git status`, start the server)
- check whether its change actually worked

So instead of copying code into a chat, you just say:
> "Users can add more items to the cart than we have in stock. Find why and fix it."

## How it thinks — the loop

```
  look around  →  make a change  →  check it  →  (not working? look again)
```

Example: a test is failing.
1. Runs the test → reads the error
2. Searches for the related code → reads the files
3. Edits the code
4. Runs the test again → passes → done

**Key point:** Claude is great when it can **check its own work**. If it can run a test, a build, or a type check, it fixes its own mistakes. Give it a way to verify.

## Watch what it's doing

While it works you'll see tool names. Learn these:

| You see | It means |
|---|---|
| `Read` | opening a file |
| `Grep` / `Glob` | searching code / finding files |
| `Edit` / `Write` | changing / creating a file |
| `Bash` | running a terminal command |
| `WebFetch` / `WebSearch` | looking something up online |

If it's going the wrong way → press **`Esc`** and correct it. Don't wait for it to finish a wrong job.

## Where to use it

- **Terminal**: run `claude` inside your project folder.
- **VS Code / Cursor extension**: same thing, friendlier UI.
- Both work the same. Pick one.

## Which model?

Type `/model` to switch.

| Task | Model |
|---|---|
| Normal coding, small fixes, UI tweaks | faster / cheaper model (e.g. Sonnet) |
| Architecture, hard bugs, big refactors | strongest model (e.g. Opus) |

## Is my code private?

Claude searches your files **on your machine**, but the parts it reads are **sent to the model** to think about.
For company code → follow your company's AI rules. Never let it read secrets (see file 6).
