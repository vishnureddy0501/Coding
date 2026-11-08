# 3. Good Prompts — Get It Right the First Time

Most "Claude did it wrong" problems are "I asked it vaguely" problems.

## The 4-part prompt

Every good request has these:

1. **What** — the task
2. **Where** — files or area (use `@` to point to files)
3. **Limits** — what NOT to do
4. **Done means** — how to verify

### ❌ Bad
```
add login
```

### ✅ Good
```
Add email + password login.
- Backend: POST /api/auth/login in @api/src/routes/auth.ts, use the existing User model.
- Frontend: login page using the Form and Button components in @web/src/components/ui.
- Don't add OAuth, password reset, or new packages.
- Done = pnpm test and pnpm typecheck pass, and the login works with the seeded test user.
```

## Habits that make Claude do it right

### 1. One thing at a time
Don't ask for "the whole checkout system". Ask for "cart API", review it, then "cart page", review it…
Small tasks = fewer mistakes, easier to review, easier to undo.

### 2. Point to examples in your code
> "Build the Orders API **the same way as** @api/src/routes/products.ts"

This is the strongest trick. Claude copies your patterns instead of inventing its own.

### 3. Say what NOT to do
Claude likes to "help" by doing extra. Stop it:
> "Only change the API. Don't touch the frontend." / "No refactoring outside this function."

### 4. Give it a way to check
> "Write a test that reproduces the bug first, then fix it."
> "Run the build after the change."

If Claude can run it, Claude can fix its own mistakes.

### 5. For bugs — give the evidence
Paste the **exact error**, the steps to reproduce, and what you expected.
> "On /checkout, clicking Pay gives `TypeError: cannot read 'id' of undefined` in the console. Expected: redirect to /success."

### 6. Ask it to explain before changing (when unsure)
> "Explain how auth works in this project. Don't change anything yet."

### 7. Screenshots for UI
Paste/drag an image into Claude: *"This card looks broken on mobile, fix it."*

### 8. Ask it to question you
> "Before you start, ask me anything that's unclear."

## When Claude gets it wrong

- Press **`Esc`** → correct it → it continues.
- Press **`Esc` twice** (or `/rewind`) → go back to an earlier point and undo its changes.
- After 2 failed corrections → **`/clear` and start fresh** with a better prompt. A messy conversation full of wrong attempts makes Claude worse, not better.
