# 5. Save Tokens (and Get Better Answers)

## First, understand "context"

Everything in the current conversation is Claude's **context**:
your messages, files it read, command outputs, `CLAUDE.md`, tools.

- Every message you send, **all of it is re-processed** → bigger context = more tokens per message.
- Bigger context also = **Claude gets dumber**. Quality drops slowly as it fills (long before it's "full").

So **saving tokens and getting better answers are the same thing**: keep the context small and focused.

Check it anytime:
```
/context     → what's using space right now
```

## The top 10 ways to save tokens

### 1. `/clear` between tasks ⭐ (biggest win)
Finished the login bug, now doing the navbar? `/clear`.
Old auth stuff is useless for the navbar — and you pay for it on every message.

### 2. `/compact` when the same task is getting long
Summarizes the conversation, keeps going. Use when you're mid-task and context is heavy.
`/compact focus on the checkout API changes` → tell it what to keep.

### 3. Point to exact files with `@`
❌ "Fix the bug in the user stuff" → Claude searches and reads 15 files.
✅ "Fix the bug in @api/src/routes/users.ts" → reads 1 file.

### 4. Keep `CLAUDE.md` short
It's loaded into **every** session. 300 lines × every session = lots of waste.

### 5. Clear prompts = fewer back-and-forth rounds
One good prompt beats five "no, not like that" messages. (See file 3.)

### 6. Stop early with `Esc`
If it's going the wrong way, stop it now — don't pay for a full wrong answer.

### 7. Use the right model
Simple stuff → cheaper/faster model. Save the strongest model for hard problems. `/model` to switch.

### 8. Don't paste huge logs
❌ Pasting 5000 lines of logs.
✅ `tail -n 50 error.log` or only the stack trace.
Same for commands: ask Claude to run `npm test -- cart.test.ts`, not the whole suite, while iterating.

### 9. Use subagents for big searches
"Use a subagent to find everywhere we handle payments and give me a short summary."
The subagent reads 20 files in **its own** context. Your main conversation only gets the summary.

### 10. Remove what you don't use
- Each **MCP server** adds its tool descriptions to context. Disconnect ones you don't use.
- Each **skill** adds a small description. Don't install 100 random skills.

## Quick rules

| Situation | Do this |
|---|---|
| New unrelated task | `/clear` |
| Same task, conversation is long | `/compact` |
| Claude failed twice on the same thing | `/clear` + better prompt |
| Need to explore a big area | subagent |
| Small edit | cheaper model, `@file` |
| Want to see usage | `/context`, `/usage` |
