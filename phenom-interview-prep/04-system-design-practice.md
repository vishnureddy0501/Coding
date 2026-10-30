# Round 2 — Practice Designs

## Design 1: Candidate–job matching platform

Core requirements:

- Recruiters publish jobs.
- Candidates maintain profiles and search/apply.
- The system recommends jobs to candidates and candidates to recruiters.
- Enterprise customer data must remain isolated.

Discuss:

- Transactional source of truth for jobs, profiles, and applications
- Search index for retrieval and filtering
- Event stream for profile/job changes
- Offline/nearline feature generation and ranking
- Online serving with cached candidates
- Feedback events, model versions, and safe rollback
- Consent, fairness evaluation, explainability, and deletion

Important distinction: retrieval cheaply produces hundreds of plausible items; ranking uses richer features to order the smaller set.

## Design 2: Notification service

Support email, SMS, and push with user preferences, scheduling, templates, provider failover, and delivery tracking.

Deep-dive topics:

- API idempotency key
- Queue partitioning and ordering needs
- Per-channel workers
- Rate limiting by provider and tenant
- Retry classification and dead-letter queues
- Preference checks both at request and send time
- Provider webhooks and deduplication

## Design 3: Interview scheduling system

Support multiple interviewers, time zones, availability, calendar conflicts, rescheduling, and notifications.

Hard parts:

- Store instants in UTC and retain display time zone
- Prevent double-booking with transactional/conditional writes
- Treat external calendars as fallible integrations
- Make create/reschedule workflows idempotent
- Reconcile state after webhook loss or delayed responses

## Design 4: LLM-powered recruiting assistant

The assistant answers questions about candidates and jobs and can take approved actions.

Cover:

- Retrieval from permission-filtered enterprise data
- Prompt-injection boundaries
- Tool allowlists and schema validation
- Human confirmation for consequential actions
- Citation/evidence in answers
- Evaluation datasets, latency, token cost, and model fallback
- Complete audit trail without exposing sensitive prompts/data

## Reusable whiteboard outline

```text
1. Functional and non-functional requirements
2. Assumptions and scale estimates
3. API/events and data model
4. High-level components and main request flow
5. Deep dive into the hardest requirement
6. Failure modes and correctness
7. Security, observability, and cost
8. Bottlenecks, trade-offs, and future evolution
```

## Self-review prompts

- Which component is the source of truth?
- Where can duplicates occur?
- Where can ordering be lost?
- What becomes a hotspot?
- What happens during a regional outage?
- How is tenant authorization enforced at every data path?
- Which metric shows that users are succeeding, not merely that servers are healthy?
