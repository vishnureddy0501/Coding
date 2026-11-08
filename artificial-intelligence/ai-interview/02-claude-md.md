# 2. CLAUDE.md — Project Memory

## The problem

Every new session, Claude forgets everything. You don't want to repeat
"we use pnpm, we use Prisma, run tests like this…" every time.

## The fix

Create a file called **`CLAUDE.md`** in your project root.
Claude reads it automatically at the start of every session.

(Claude also reads `AGENTS.md` — the same idea, used by other AI tools too.)

## Quick start

Inside Claude, type:
```
/init
```
It scans your project and writes a first `CLAUDE.md`. **Then read it and fix it.**

## What to write — a good example (full stack app)

```md
# Project: ShopApp

## Stack
- Frontend: React + TypeScript + Tailwind (in /web)
- Backend: Node + Express + Prisma + Postgres (in /api)

## Commands
- Install: pnpm install
- Dev: pnpm dev
- Test: pnpm test
- Type check: pnpm typecheck   ← run before saying a task is done

## Rules
- Use Prisma for all DB access. No raw SQL.
- API routes live in api/src/routes. One file per resource.
- Reuse components from web/src/components/ui before making new ones.
- Don't add new npm packages without asking.
- Never edit files in api/prisma/migrations by hand.
```

## The simple test for every line

> **"If I delete this line, will Claude probably do the wrong thing?"**
> Yes → keep it. No → delete it.

## Do ✅ / Don't ❌

| ✅ Do | ❌ Don't |
|---|---|
| Be specific: "run `pnpm test` before finishing" | Vague: "test your work" |
| "Use 2-space indentation" | "Write clean code" |
| Things Claude **can't guess** from the code | Things it can see in `package.json` |
| Keep it short (30–100 lines) | Paste your whole folder tree or API docs |
| Update it when the project changes | Write it once and forget it |

Why short? **This whole file is loaded into every session** → long file = tokens wasted every time.

## Where it can live

| File | Who it's for |
|---|---|
| `~/.claude/CLAUDE.md` | You, in all projects (your personal style) |
| `./CLAUDE.md` | The whole team (commit it to git) |
| `./CLAUDE.local.md` | Only you, this project (don't commit) |
| `./web/CLAUDE.md`, `./api/CLAUDE.md` | Loaded only when working in that folder — great for full stack repos |

## Important

`CLAUDE.md` is **advice, not a lock**. Claude *should* follow it, but it's not forced.
If something must **never** happen (like reading `.env`) → use permissions (file 6).

## Tip

If Claude keeps making the **same mistake**, that's a missing line in `CLAUDE.md`.
Just say: *"Add a rule to CLAUDE.md so you don't do this again."*

## Final example — a complete frontend `CLAUDE.md`

Copy this, then change it to match your project. Every line is specific,
something you can check, and something Claude can't guess from the code.

```md
# Project: ShopApp Web (frontend)

## Commands
- Install: pnpm install        (never npm or yarn)
- Dev: pnpm dev                (http://localhost:5173)
- Lint: pnpm lint
- Type check: pnpm typecheck
- Test: pnpm test
- Before saying a task is done: run lint + typecheck + test, and all must pass.

## Stack
- React 18 + TypeScript (strict) + Vite
- Styling: Tailwind only
- Server data: TanStack Query
- Shared client state: Zustand

## Folder rules
- src/components/ui/ → shared building blocks (Button, Modal, Input). Reuse these first.
- src/features/<name>/ → everything for one feature (components, hooks, api).
- src/generated/ → auto-generated API types. Never edit by hand.

## Code rules
- Function components and hooks only. No class components.
- No `any`. Use `unknown` and narrow the type.
- No inline `style={{}}` and no new .css files. Use Tailwind classes.
- No `fetch` inside `useEffect`. Use TanStack Query hooks.
- One component per file. PascalCase file names.
- Imports go through `@/` (e.g. `@/components/ui/Button`).
- Never use `dangerouslySetInnerHTML` without sanitising.

## UI quality
- Every async screen shows a loading state, an error state and an empty state.
- Accessibility: semantic HTML, keyboard works, images have alt, inputs have labels.
- Lazy-load routes. Don't import all of lodash or moment.

## Testing
- React Testing Library. Query by role or label, not by test-id or class.
- Test what the user sees, not internal state.
- New component → add a co-located `Name.test.tsx`.

## Ask me first before
- Adding a new npm package
- Changing a shared component in src/components/ui/
- Renaming or moving files
```

About 45 lines: short enough to load cheaply in every session, and each line
passes the "if I delete this, will Claude do the wrong thing?" test.
