# Gmail Connection and Tokens

[Back](README.md)

## 1. Connect flow

```mermaid
sequenceDiagram
    participant U as User
    participant A as FastAPI
    participant G as Google
    participant D as Database
    U->>A: Click Connect Gmail
    A-->>U: Open Google consent
    U->>G: Approve requested access
    G->>A: Return authorization code and state
    A->>A: Verify one-use state
    A->>G: Exchange code for tokens
    G-->>A: Access token and refresh token when issued
    A->>D: Encrypt and store credentials
    A-->>U: Connected
```

**Setup:** enable Gmail API, create a Web OAuth client, and register the exact FastAPI callback URL.

Ask for `gmail.send` to send. Add `gmail.readonly` if receiving/reply detection is required; reading access can require additional Google verification. Request `access_type="offline"` for background jobs.

`state` ties the callback to the app user who started the flow. Validate it once before exchanging the code. The frontend receives connection status, not Google tokens. [Google OAuth](https://developers.google.com/identity/protocols/oauth2/web-server), [scopes](https://developers.google.com/workspace/gmail/api/auth/scopes)

## 2. Access token vs refresh token

| | Access token | Refresh token |
| --- | --- | --- |
| Purpose | Call Gmail now. | Obtain another access token. |
| Lifetime | Short-lived; use its returned expiry. | Longer-lived, but may be revoked. |
| Storage | Backend only. | Encrypted backend database. |
| Used by | Worker calling Gmail. | Backend/worker refreshing credentials. |

```text
Job becomes due → access token valid? → send
                           ↓ expired
                  use refresh token
                           ↓
                  new access token → send
```

Preserve an existing refresh token if Google does not return a new one. If refresh fails permanently, pause that mailbox and show “Reconnect Gmail.” Never log tokens. Disconnect stops future jobs and removes credentials.

## 3. Receiving replies

```text
Gmail watch → Google Pub/Sub → verified FastAPI webhook
           → SQS sync job → fetch Gmail changes → save messages
           → match reply → stop future follow-ups
```

Notifications are hints. Workers fetch actual changes using the last saved history checkpoint and advance it only after success. Renew the watch daily and run periodic checks for missed notifications. [Gmail push](https://developers.google.com/workspace/gmail/api/guides/push)

Match replies using mailbox, sender, reply headers, and thread ID. An open/click is only a tracking signal, not proof of a human reply.
