# 8. Cheatsheet

## Start Claude

| Command | What it does |
|---|---|
| `claude` | start a session in this folder |
| `claude "explain this project"` | start with a question |
| `claude -c` | continue your last session |
| `claude -r` | pick an older session to resume |
| `claude -p "question"` | answer once and exit (for scripts/CI) |
| `cat error.log \| claude -p "what's wrong?"` | send output into Claude |

## Inside Claude

| Command / key | What it does |
|---|---|
| `/init` | create CLAUDE.md |
| `/clear` | fresh conversation (do this between tasks) |
| `/compact` | shrink the conversation, keep going |
| `/context` | see what's using space |
| `/model` | switch model |
| `/permissions` | see allow/ask/deny rules |
| `/memory` | edit memory / CLAUDE.md files |
| `/mcp` | see connected tools |
| `/plugin` | browse plugins |
| `/rewind` | go back and undo changes |
| `/help` | all commands |
| `@path/file.ts` | point Claude to a file |
| `!npm test` | run a shell command yourself, output goes to Claude |
| `Shift+Tab` | switch mode (default / accept edits / plan / auto) |
| `Esc` | stop Claude |
| `Esc Esc` | rewind to an earlier message |
| `Ctrl+G` | edit the plan in your editor |
| `Shift+Enter` | new line in your prompt |
| paste image | show Claude a screenshot |

## Files to know

| File | Purpose |
|---|---|
| `CLAUDE.md` | project rules (shared) |
| `CLAUDE.local.md` | your personal project notes (not committed) |
| `~/.claude/CLAUDE.md` | your rules for all projects |
| `.claude/settings.json` | permissions + hooks (shared) |
| `.claude/settings.local.json` | your personal settings |
| `.claude/skills/<name>/SKILL.md` | a skill |

## The 10 golden rules

1. Write a short, specific `CLAUDE.md`.
2. One small feature at a time.
3. Prompt = what + where + limits + done-means.
4. Point to an existing file as the pattern.
5. Plan mode for DB, auth, payments, big changes.
6. Let Claude verify: tests, type check, build.
7. Review the diff yourself. You own the code.
8. `/clear` between tasks. Failed twice? `/clear` and re-prompt.
9. Deny `.env` reading. Never paste secrets.
10. Add skills/subagents/hooks/MCP only when you feel the need.
