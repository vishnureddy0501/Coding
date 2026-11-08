# 6. Safety & Permissions

Claude can run commands and edit files. You decide **how much freedom** it gets.

## Modes (press `Shift+Tab` to switch)

| Mode | What happens | Use when |
|---|---|---|
| **Default** | Asks before edits and commands | Learning, risky work |
| **Accept edits** | Edits files freely, asks for commands | Normal coding |
| **Plan** | Read-only, can't change anything | Planning big features |
| **Auto** | Approves safe actions itself | You trust the setup |

Always know which mode you're in (shown at the bottom).

## Permissions — your hard rules

Three kinds:
- **allow** → do it without asking
- **ask** → always ask me first
- **deny** → never allowed (blocked by the tool, not just "please don't")

If rules conflict: **deny wins**, then ask, then allow.

### Example: `.claude/settings.json` (commit it so your team shares it)

```json
{
  "permissions": {
    "allow": [
      "Bash(pnpm test:*)",
      "Bash(pnpm build)",
      "Bash(pnpm typecheck)",
      "Bash(git status)",
      "Bash(git diff:*)"
    ],
    "ask": [
      "Bash(git push:*)",
      "Bash(pnpm add:*)"
    ],
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./secrets/**)",
      "Bash(rm -rf:*)"
    ]
  }
}
```

- `allow` = boring safe stuff, so it stops asking you 20 times.
- `ask` = things that affect others (push, new packages).
- `deny` = secrets and dangerous things.

See your rules anytime: `/permissions`

**Test it:** make a fake `.env`, ask Claude to read it → it should refuse.

## CLAUDE.md vs Permissions

| CLAUDE.md | Permissions |
|---|---|
| "Please do it this way" | "You can / can't do this" |
| Advice | Enforced |
| "Use the existing components" | "Can't read `.env`" |

## Secrets — golden rules

1. **Never paste API keys or passwords into the chat.** Put them in `.env` yourself.
2. **Deny reading `.env`** in permissions.
3. Make sure `.env` is in `.gitignore` (ask Claude to check before pushing).
4. Use strong secrets: `openssl rand -base64 32`.

## Don't trust blindly — review AI code for security

AI-written code often has small security holes. Common ones to look for:

| Problem | Example |
|---|---|
| Missing auth check on server | Admin API works for any logged-in user |
| Data in the URL | Form without `method="post"` puts emails in the URL |
| Leaky errors | "Email already exists" tells attackers who has an account |
| Weak/default secrets | Empty JWT secret falls back to a known default |
| SQL injection / no input validation | Raw string queries, no zod/validation |

Tip: ask a **fresh session** (or another tool) to review for security —
the same conversation that wrote the code tends to approve its own work.
```
/clear
Review the auth and payment code for security problems. List issues by severity. Don't fix yet.
```
Then decide: fix now, or note it for later. Never just ignore it.

## Undo

- `Esc` `Esc` or `/rewind` → go back to an earlier point (undo Claude's file changes).
- And use **git**: commit often so you can always go back.
