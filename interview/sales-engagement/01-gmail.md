# 1. Gmail: Connect and Receive

[Back](README.md)

## Connect Gmail

OAuth means: **Google lets us access the user's Gmail with permission, without giving us their password.**

```mermaid
sequenceDiagram
    participant U as User
    participant A as FastAPI
    participant G as Google
    participant D as Database
    U->>A: Click Connect Gmail
    A-->>U: Redirect to Google consent
    U->>G: Approve send and read access
    G->>A: Return temporary code and state
    A->>A: Check one-use state
    A->>G: Exchange code for tokens
    G-->>A: Tokens
    A->>D: Encrypt and save tokens
    A-->>U: Connected
```

**Setup:** enable Gmail API, create a Web OAuth client, configure consent/test users, and register the exact backend callback URL.

Ask for `gmail.send` and `gmail.readonly`. Request `access_type="offline"` so scheduled jobs can run when the user is away. Reading scopes are restricted and may require Google verification. [Scopes](https://developers.google.com/workspace/gmail/api/auth/scopes)

`state` is a random, short-lived value tied to the app user. Validate and consume it once to prevent connecting an account through a forged callback. A popup is optional; a normal redirect is simpler.

### Tokens

| Token | Use |
| --- | --- |
| Access token | Short-lived permission to call Gmail. |
| Refresh token | Get another access token without asking the user again. |

Store tokens only on the backend; encrypt refresh tokens. Preserve the existing refresh token if Google omits a new one. Refresh rejected? Pause work and show “Reconnect Gmail.”

Disconnect: mark disconnected → stop pending sends/watch → revoke access → remove credentials.

### Python names to recognize

| Syntax | Meaning |
| --- | --- |
| `Flow.from_client_config(...)` | Configure Google's web OAuth flow. |
| `flow.authorization_url(...)` | Create the consent URL. |
| `flow.fetch_token(code=code)` | Exchange callback code for tokens, after state validation. |
| `credentials.refresh(Request())` | Refresh expired access credentials. |
| `build("gmail", "v1", credentials=credentials)` | Create a Gmail client. |

Use the **web flow**, not a desktop app's local login flow. [Google OAuth](https://developers.google.com/identity/protocols/oauth2/web-server)

## Receive emails

```text
Gmail changes → Google Pub/Sub → FastAPI webhook
              → save pending sync → worker fetches changes → database → UI
```

Gmail notifications are hints, not the full email. Verify Pub/Sub's signed identity and expected audience before accepting them. Acknowledge only after pending work is safely saved.

| Gmail method | Purpose |
| --- | --- |
| `users().watch(...).execute()` | Start mailbox notifications. Renew daily before expiry. |
| `users().messages().list(...).execute()` | Get message IDs, with pagination. |
| `users().messages().get(...).execute()` | Fetch one message's details. |
| `users().history().list(...).execute()` | Get changes since our last saved `historyId`. |

First connection: record a starting checkpoint → import required messages → fetch changes since that checkpoint.

Later: read checkpoint → fetch all changed-message pages → upsert messages → advance checkpoint **after success**. Keep history IDs as strings. On history `404`, rebuild the required mailbox view.

Run sync one mailbox at a time and periodically reconcile missed notifications. Do not advance the sync checkpoint just because a watch renewal returns a newer ID. [Push](https://developers.google.com/workspace/gmail/api/guides/push), [sync](https://developers.google.com/workspace/gmail/api/guides/sync)

**Reply matching:** check inbound sender, mailbox, `In-Reply-To`/`References`, and Gmail thread ID. Do not rely only on the subject. Save once, then stop that prospect's future follow-ups.
