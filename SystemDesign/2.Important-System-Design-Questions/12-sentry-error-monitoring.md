# 12 — Sentry Error Monitoring: Frontend Only ★★★

Sentry watches your Vue application in the user’s browser. When an unexpected frontend error happens, it sends the error to Sentry so you can see and fix it.

```text
User clicks Export
    ↓
Vue/JavaScript error happens
    ↓
Sentry records the error, route, browser, release, and safe tags
    ↓
Sentry dashboard creates/groups an Issue
    ↓
Developer sees the real source file + line and fixes it
```

Sentry is for unexpected crashes and broken UI. It is not Amplitude; Amplitude tells you which features users use.

## The important truth about debugging

Sentry can show the line where code failed, but that line is not always the root cause. An earlier click, route change, API response, or bad state may have caused it.

```text
User opens Deals Grid
    ↓
Applies a filter
    ↓
API returns unexpected data
    ↓
Clicks Export
    ↓
DealsGrid.vue crashes at line 245
```

Sentry gives you the evidence leading to the failure. You still use that evidence to reproduce and debug the real root cause.

## 1. Low-level integration architecture

```text
Vue application starts
        ↓
Sentry Browser/Vue SDK is initialized once
        ↓
SDK listens for:
  - Vue component errors
  - unhandled JavaScript errors
  - unhandled Promise rejections
        ↓
User hits an error
        ↓
SDK adds context and queues error in browser
        ↓ HTTPS using DSN
Sentry ingestion service
        ↓
Issue grouped by same root cause
        ↓
Alert / Sentry dashboard
```

The **SDK** is simply Sentry’s ready-made frontend package. It saves you from manually collecting errors and making HTTP requests to Sentry.

## 2. One-time setup

### In Sentry website

1. Sign in to Sentry.
2. Create a **JavaScript/Vue** project for the Aviso frontend.
3. Create environments: `staging` and `production`.
4. Copy the project **DSN**.

The DSN tells the browser SDK which Sentry project should receive errors. It is a project connection value, not an admin password.

### In `ui-aviso-cdn`

```text
Install Sentry Vue/Browser SDK
        ↓
Create one sentry.js setup file
        ↓
Call Sentry.init(...) before Vue mounts
        ↓
Import this setup from the application bootstrap file
```

Keep Sentry setup in one place, for example:

```text
src/monitoring/sentry.js
```

Do not initialize Sentry inside individual Vue components.

## 3. What initialization needs

Conceptually, your setup has only these values:

```js
Sentry.init({
  dsn: 'frontend-project-dsn',
  environment: 'production',
  release: 'ui-aviso-cdn@<git-commit>'
});
```

| Value | Why it matters |
| --- | --- |
| `dsn` | Sends events to the correct Sentry project. |
| `environment` | Separates staging errors from production errors. |
| `release` | Shows which deployed code version introduced/fixed an error. |

The Vue integration automatically catches most component render/lifecycle errors. The browser integration catches uncaught JavaScript errors and unhandled Promise rejections.

## 4. What happens when a Vue error occurs?

Example:

```text
DealsGrid.vue tries to read deal.owner.name
but deal.owner is null
        ↓
JavaScript throws TypeError
        ↓
Sentry SDK captures stack trace in browser
        ↓
Sends event with route, browser, release, environment
        ↓
Sentry groups matching TypeErrors into one Issue
```

Without Sentry, you may only hear “Deals page is broken.” With Sentry, you can see how many users hit it, which release caused it, and where in code it happened.

## 5. Most useful Sentry features

| Feature | What it gives you | How to achieve it |
| --- | --- | --- |
| Error monitoring | Crashes grouped into Issues with stack trace | Initialize Sentry before Vue mounts. |
| Source maps | Original `.vue` file and line instead of minified bundle line | Upload source maps from CI for every release. |
| Breadcrumbs | Timeline before error: clicks, route changes, API calls | Browser SDK captures many automatically; add a few safe custom breadcrumbs for important flows. |
| Session Replay | Visual replay of user actions before an error | Enable Replay with low sampling and strict privacy masking. |
| Tags/context | Filter errors by tenant, route, module, release | Set safe tags after login and when module changes. |
| Alerts | Team knows about important production errors quickly | Create an alert for new/high-volume production Issues. |

### Breadcrumbs: understand the sequence

Sentry's browser SDK can automatically record browser activity such as UI clicks, route/location changes, HTTP requests, and console activity. In the Issue page, breadcrumbs appear as a timeline before the exception.

For an important business step, you can also add a small custom breadcrumb:

```text
category: deals
message:  export started
data:     { route: deals-grid, filter_count: 2 }
```

Add only useful, safe breadcrumbs. Never include customer data, deal names, email, tokens, or raw request payloads. [Sentry breadcrumbs](https://docs.sentry.io/platforms/javascript/guides/svelte/enriching-events/breadcrumbs/)

### Session Replay: see what happened before the crash

Session Replay can show a recording-like view of the frontend session around an error. It is useful when the stack trace says *where* the crash occurred but you need to see what the user clicked or which page state they reached.

```text
Enable Replay integration
    ↓
Record a small sample of normal sessions
    ↓
Always/mostly keep replays for sessions with an error
    ↓
Open replay from the Sentry Issue page
```

For Aviso, configure privacy first: mask text and block sensitive CRM/customer areas before enabling replay in production. Start with staging, inspect a replay, then enable production with conservative sampling.

Replay and breadcrumbs are debugging clues, not proof of root cause. [Sentry Issue Details](https://docs.sentry.io/product/issues/issue-details/)

## 6. Source maps: the most important production step

Production Vue/webpack builds turn many source files into compressed JavaScript bundles. Without source maps, Sentry may show this:

```text
app.8d3c.js:1:45820     ← hard to debug
```

With source maps uploaded for the same release, Sentry shows this:

```text
src/components/deals/DealsGrid.vue:245     ← useful
```

```text
CI/CD
  1. Get Git commit → release value
  2. Build frontend and generate source maps
  3. Upload maps to Sentry using build-only auth token
  4. Deploy exactly that build
```

The maps must be uploaded before errors happen for that release. [Sentry source-map guidance](https://docs.sentry.io/platforms/javascript/guides/hono/sourcemaps/troubleshooting_js)

## 7. Context to attach after login

After login, add only safe context:

```text
user ID:     currentUserId
tags:        tenant_id, module, route, release
```

Example idea:

```text
User: user_123
Tags: tenant_id=tenant_45, module=deals, route=deals-grid
```

On logout, clear the Sentry user/context. Otherwise a later person using the same browser might be attached to the wrong user.

Do not attach email, contact/deal names, CRM payloads, tokens, cookies, passwords, or raw MIKI prompts unless there is explicit privacy approval.

## 8. When you capture an error manually

Most errors are automatic. Use manual capture only when you catch an unexpected error and prevent it from being thrown again:

```text
try
  export report
catch unexpected network/API failure
  show “Export failed. Try again.”
  send caught exception to Sentry
```

Do not send normal validation messages, a cancelled request, expected `404`, or every API `400` to Sentry. That creates noise.

## 9. How you use Sentry day to day

When a production issue appears:

1. Check the **release**: did it start after a deployment?
2. Check the source-file line from the stack trace.
3. Check tags: tenant, route, module, browser.
4. Check how many users/events are affected.
5. Reproduce, fix, deploy a new release, then resolve the Issue.

Create alerts only for high-volume or new production issues at first. Too many alerts make them useless.

## 10. What you need to remember

```text
Initialize once before Vue mounts.
Set environment + release.
Upload source maps in CI/CD.
Attach safe user/tenant/route context after login.
Use manual capture only for caught, unexpected errors.
Never send secrets or customer data.
```

## Quick check

**Why initialize Sentry before Vue mounts?**  
So it can capture errors from the first Vue components that render.

**Why does a production stack trace need source maps?**  
The deployed JavaScript is bundled/minified; maps translate it back to your original Vue file and line.

**Does Sentry replace Amplitude?**  
No. Sentry explains errors; Amplitude explains feature usage.
