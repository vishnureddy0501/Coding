# 9. How Claude Code Is Built — High-Level Architecture

> Note: Anthropic hasn't published the full internal design. This is the
> **mental model** you can explain in an interview, based on public docs and
> how the tool behaves. The tech stack points (TypeScript, React + Ink) are
> publicly known.

## The big picture in one line

**Claude Code = a program on your machine (the "harness") + the Claude model in the cloud.**
The model *thinks*. The harness *does things* and *shows things*.

```
 ┌─────────────────────────── YOUR MACHINE ───────────────────────────┐
 │                                                                     │
 │   YOU ──types──►  FRONTEND (UI)                                     │
 │                   terminal / VS Code / desktop / web                │
 │                        │   ▲                                        │
 │                        ▼   │ events (text, tool calls, dialogs)     │
 │                   HARNESS (the "engine")                            │
 │                   - agent loop                                      │
 │                   - tools (Read, Edit, Bash, …)                     │
 │                   - permissions + hooks                             │
 │                   - context (CLAUDE.md, history, memory)            │
 │                        │   ▲                                        │
 └────────────────────────┼───┼────────────────────────────────────────┘
                          ▼   │  HTTPS (streaming)
                   ┌────────────────┐
                   │  Claude model  │   (Anthropic API, in the cloud)
                   └────────────────┘
```

Important: **the model never touches your files directly.** It only *asks*
for a tool ("please run `npm test`"). The harness checks permissions, runs it,
and sends the result back.

## The backend part — the agent loop

This is the heart of Claude Code. It's a simple loop:

```
1. Build the request:  system prompt + CLAUDE.md + chat history + tool list
2. Send it to the model (streaming)
3. Model replies with either:
      a) plain text            → show it, loop ends, wait for you
      b) a tool call           → go to step 4
4. Harness checks: allowed?  (permission rules, hooks, ask the user?)
5. Run the tool (read file, edit, run command…)
6. Add the tool result to the history
7. Go back to step 2
```

Example: *"fix the failing test"*

| Turn | Model says | Harness does |
|---|---|---|
| 1 | call `Bash: npm test` | runs it, sends back the error |
| 2 | call `Read: cart.ts` | sends back the file |
| 3 | call `Edit: cart.ts` | asks you / applies the edit |
| 4 | call `Bash: npm test` | sends back "all passing" |
| 5 | text: "Fixed it, the bug was…" | shows it, loop stops |

### Main building blocks

| Part | Job |
|---|---|
| **Agent loop** | Talks to the model, runs tools, repeats until done |
| **Tools** | Small functions: `Read`, `Edit`, `Write`, `Bash`, `Grep`, `WebFetch`, … Each has a name, a description and an input schema (JSON) so the model knows how to call it |
| **Permissions** | Decide: allow / ask / deny for each tool call (settings + permission mode) |
| **Hooks** | Your own scripts that run before/after events (e.g. run prettier after every edit) |
| **Context manager** | Loads `CLAUDE.md` + memory, and summarises (compacts) old history when it gets too long |
| **MCP clients** | Connect to outside tools (Jira, Slack, DBs) — they show up as extra tools |
| **Subagents** | A fresh, smaller loop with its own context, used for side tasks; only the summary comes back |

## Tech stack

| Layer | Technology |
|---|---|
| Language | **TypeScript** |
| Runtime | JavaScript runtime (Node-style), shipped as an npm package / native binary |
| Terminal UI | **React + Ink** (Ink = React that renders to the terminal instead of the browser) |
| VS Code UI | A VS Code extension with a **webview** (a small web page inside VS Code) |
| Model | Claude via the **Anthropic API**, streamed over HTTPS |
| Config | JSON settings files (`settings.json`), Markdown (`CLAUDE.md`, skills) |
| Extensions | MCP servers, hooks, plugins, skills |

## Frontend architecture

### Key idea: one engine, many screens

The **same engine** runs behind every screen. Only the drawing layer changes:

```
                 ┌─────────► Terminal   (React + Ink → text + colours)
                 │
  ENGINE  ── events ───────► VS Code    (webview → HTML/CSS)
                 │
                 ├─────────► Desktop app
                 │
                 └─────────► Web (claude.ai/code)
```

The engine doesn't care *how* things are drawn. It just sends events like
"new text", "tool started", "need user answer". Each frontend decides how to show them.

### How the terminal UI works (React + Ink)

If you know React, you already know this:

```tsx
// simplified idea, not real Claude Code source
function App() {
  const [messages, setMessages] = useState([]);
  return (
    <Box flexDirection="column">
      {messages.map(m => <Message key={m.id} msg={m} />)}
      <PromptInput />
    </Box>
  );
}
```

| Web React | Ink (terminal React) |
|---|---|
| `<div>` | `<Box>` (uses flexbox layout) |
| `<span>` | `<Text color="green">` |
| renders to the DOM | renders to text + ANSI colour codes |
| `onClick` | keyboard input (`useInput`) |

So the terminal screen is really **a React component tree**. When state
changes (new text arrives), React re-renders and Ink redraws only the part
of the terminal that changed.

### How text appears "live" (streaming)

```
model streams tokens ──► engine ──► state update ──► React re-render ──► you see words appear
   "Fix" "ing" " the" …
```

The model sends the answer in small chunks. Each chunk updates state, so the
message grows on screen word by word instead of appearing all at once.

### How the options / dialogs appear in between

Examples: the **"Allow this command? Yes / No"** prompt, or the
**multiple-choice question** Claude sometimes asks you.

These are **just tool calls that pause the loop**:

```
1. Model calls a tool, e.g. Bash("rm -rf build")      or  AskUserQuestion(...)
2. Engine: "this needs the user" → emits a "need input" event
3. Frontend renders a dialog component in the chat:

      ┌───────────────────────────────────┐
      │ Allow Bash: rm -rf build ?        │
      │  › Yes                            │
      │    Yes, and don't ask again       │
      │    No, tell Claude what to do     │
      └───────────────────────────────────┘

4. The loop is WAITING (an awaited promise) until you pick
5. Your choice goes back to the engine
6. Engine runs the tool (or not) and sends the result to the model
7. Loop continues
```

So the dialog sits "in between" because it is literally **in the middle of
the loop** — between the model asking and the tool running.

In the terminal it's an Ink component (arrow keys + Enter).
In VS Code it's the same event drawn as HTML buttons in the webview.

### What you see on screen = list of components

| On screen | What it is |
|---|---|
| Your message | user message component |
| Claude's text | assistant message, streams in |
| `Read(cart.ts)` row | tool-call component (collapsed, shows status) |
| Diff with red/green lines | edit result component |
| Yes/No box | permission dialog component |
| Spinner "Thinking…" | loading state while waiting on the model |
| Bottom line (model, tokens) | status line |
| Input box | prompt input component (handles `/commands`, `@files`) |

## Interview answer (30 seconds)

> "Claude Code is a TypeScript app that runs locally. At its core is an
> **agent loop**: it sends the conversation plus a list of tools to the
> Claude API, the model replies with text or a tool call, the harness checks
> permissions, runs the tool, and feeds the result back until the task is
> done. The UI is **React rendered to the terminal with Ink**, and the same
> engine also drives VS Code, desktop and web frontends through events.
> Things like permission prompts are tool calls that **pause the loop** and
> render a dialog until the user answers."
