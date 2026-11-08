# 4. Daily Workflow — Building a Feature

The flow senior devs use. Learn it once, use it for everything.

```
1. Explore  →  2. Plan  →  3. Build  →  4. Verify  →  5. Review  →  6. Commit  →  /clear
```

## Example: "Add a wishlist" to a full stack app

### 1. Explore (understand first)
```
How are products and users stored, and how does the cart feature work end to end?
Don't change anything.
```
Claude reads the code and explains. Now it (and you) understand the project.

### 2. Plan (for anything big)
Switch to **plan mode** (`Shift+Tab` until it says plan, or `/plan`).
In plan mode Claude can only read and think — **it can't edit files**.
```
Plan a wishlist feature: DB table, API endpoints, and a wishlist page.
Follow the same pattern as the cart. Keep it simple — no sharing, no notifications.
```
**Read the plan.** Fix it now — fixing a plan costs seconds, fixing code costs hours.
Check: which tables? which files change? how will it be tested?

`Ctrl+G` opens the plan in your editor if you want to edit it directly.

### 3. Build
Approve the plan → Claude builds it.
Watch the first few steps. `Esc` if it drifts.

### 4. Verify
Make sure Claude actually ran:
- tests (`pnpm test`)
- type check / lint
- and for UI: open the page yourself and click around

### 5. Review
```
Show me the important changes and anything I should review carefully.
```
Also look at `git diff` yourself. **You** own this code, not Claude.

### 6. Commit
```
Commit this with a clear message.
```

### 7. `/clear`
Feature done → clean slate for the next one.

## When to plan vs just do it

| Just do it | Plan first |
|---|---|
| Fix a typo, change a color, add a field to a form | Database changes, migrations |
| Small bug with a clear error | Authentication / authorization |
| Rename a function | Payments |
| Add one simple endpoint | Changes across frontend + backend + DB |
| | Big refactors |

**Rule:** If it's hard to undo → plan it.

## Full stack tips

- **Backend first, then frontend.** Build + test the API, then the UI uses a known-good API.
- **Have Claude write tests for the API.** Then every future change gets checked automatically.
- **Auth checks belong on the server.** Hiding a button is not security. Say it in the plan.
- **Migrations**: always review the generated migration before running it.
- **Let Claude run the dev server and read errors** instead of you copy-pasting them.

## Debugging flow
```
1. "Here's the error: <paste>. Steps: <steps>. Find the root cause, don't fix yet."
2. Read its explanation. Does it make sense?
3. "Write a failing test for it, then fix it."
```
Finding the cause first stops Claude from randomly changing code until the error disappears.
