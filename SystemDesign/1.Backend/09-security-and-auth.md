# 09 — Backend security essentials

Security starts with knowing who the user is and what they can do.

## Authentication vs authorization

| Term | Question |
|---|---|
| Authentication (AuthN) | Who are you? |
| Authorization (AuthZ) | Are you allowed to do this? |

Example:

```text
JWT proves the user is Vishnu → authentication
Check user owns this job → authorization
```

## Sessions, JWT, and OAuth

| Approach | Good for |
|---|---|
| Server-side session | Traditional web apps; easy revoke |
| JWT access token | APIs/mobile; stateless verification |
| OAuth | “Login with Google” and third-party authorization |

JWT is not automatically more secure. Keep it short-lived, validate signature/expiry, and never place sensitive information in its payload.

## Basic API protections

| Threat | Protection |
|---|---|
| Brute force / abuse | Rate limit login and expensive APIs |
| SQL injection | Parameterized queries / ORM correctly |
| Weak passwords | Hash with bcrypt/argon2, never encrypt/plain text |
| Secret leak | IAM role + Parameter Store/Secrets Manager |
| Unauthorized object access | Check owner/role on every protected API |
| Huge upload | File size/type limits; direct object storage upload |

## CORS and CSRF

- **CORS:** browser rule controlling which frontends may call your API.
- **CSRF:** malicious site causes a browser that has cookies to send unwanted request. Protect cookie-based state-changing endpoints with CSRF tokens/SameSite cookies.

## Secrets

Local development can use ignored `.env`.

Production should use cloud secret/config service and an IAM role. Never commit keys, include them in Docker image, or print them in logs.

## Check yourself

1. Does JWT authorization prove a user owns a resource?
2. Why is password hashing different from encryption?
3. Is CORS authentication?

### Answers

1. No. You still check ownership/permissions in the service.
2. Hashing is one-way verification; encryption is reversible with a key.
3. No. CORS is a browser policy, not access control.

## Practice: delete a job posting

**Question:** Design `DELETE /jobs/{id}` securely.

**Answer:** Authenticate user, fetch job or use a query scoped by `company_id/user_id`, verify user has recruiter/admin permission, then delete/soft-delete. Return 404 for missing job; do not trust a `company_id` sent by the frontend alone.
