# 7. Power Features — Skills, Subagents, Hooks, MCP

You don't need these on day one. **Use one when you feel the pain it solves.**

| Pain | Feature |
|---|---|
| I type the same long instructions again and again | **Skill** |
| Claude needs to read a lot, and it fills my conversation | **Subagent** |
| Something must happen *every single time* (format, lint) | **Hook** |
| Claude needs to talk to an outside tool (DB, Jira, Figma, GitHub) | **MCP** |
| I want a ready-made bundle from a company/tool | **Plugin** |

---

## Skills — save a process, reuse it

A skill is a saved "how to do X" recipe. Claude loads it only when needed (so it doesn't waste tokens otherwise).

**Make one:** create `.claude/skills/new-api/SKILL.md`

```md
---
name: new-api
description: Create a new REST API endpoint in this project. Use when adding or changing backend routes.
---

Create this endpoint: $ARGUMENTS

1. Look at an existing route in api/src/routes as the pattern.
2. Add input validation with zod.
3. Add the route, service, and Prisma query.
4. Write a test in api/tests.
5. Run pnpm test and pnpm typecheck.
6. Summarize the files you changed.
```

**Use it:**
```
/new-api GET /api/orders/:id — return one order for the logged-in user
```
Or just ask normally — if the **description** matches, Claude uses the skill on its own.

Tips:
- The `description` is how Claude decides to use it. Make it clear: *what* + *when*.
- For risky skills (deploy, release) add `disable-model-invocation: true` so only **you** can run it.
- `CLAUDE.md` = facts ("we use Prisma"). Skill = steps ("how to add an endpoint").
- Only install skills from people you trust — they can run scripts.

Good skills for full stack: `new-api`, `new-page`, `fix-bug`, `write-tests`, `review`.

---

## Subagents — a helper with its own memory

A subagent is a second Claude that does one focused job **in its own context** and returns just a short report.

**Why?** Your main conversation stays small and clean.

```
Use subagents to investigate in parallel:
1. how auth works,
2. how orders are stored,
3. which UI components we can reuse for an admin page.
Each returns a short summary with file paths. Don't change anything.
```
5 helpers reading 40 files → you get 5 short summaries.

Built-in ones: **Explore** (read-only searching), **Plan**, **general-purpose**.

❌ Don't make "Senior Genius Architect" agents — a fancy title doesn't make it smarter. Subagents help because of **separate context**, not personality.

---

## Hooks — automatic actions

A hook runs a command automatically at certain moments (for example, after Claude edits a file).
Unlike `CLAUDE.md`, it **always** runs — Claude can't forget it.

Example idea: after every file edit → run Prettier.
```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [{ "type": "command", "command": "jq -r '.tool_input.file_path' | xargs npx prettier --write" }]
      }
    ]
  }
}
```
(lives in `.claude/settings.json`). Easiest way: ask Claude *"set up a hook that formats files after you edit them."*

---

## MCP — connect Claude to other tools

MCP servers let Claude use outside services: GitHub, your database, Jira, Figma, a browser, Sentry…

```
claude mcp add <name> ...     → add a server
/mcp                          → see connected servers
```
Full stack examples:
- **Database MCP** → "how many orders failed today?"
- **Browser/Playwright MCP** → Claude opens your app and clicks through it to test UI
- **GitHub MCP** → read issues, create PRs

⚠️ Each MCP adds to your context (tokens). Only connect what you use.

---

## Plugins — ready-made bundles

A plugin = skills + MCP + more, packaged by someone (e.g. Stripe's plugin for payments).
```
/plugin      → browse and install
```
Same rule: trust the source.

---

## Advanced (later)

- **Git worktrees**: separate copies of your repo, so several Claude sessions build different features at the same time without clashing.
- **`claude -p "..."`**: run Claude once from a script or CI (e.g. auto-review a PR).
