# Elasticsearch for Customer Success

This folder explains only what is needed to use Elasticsearch for search in a Customer Success product.

MongoDB remains the main database. Elasticsearch holds a smaller, search-friendly copy of the data.

```mermaid
flowchart LR
    Mongo[(MongoDB<br/>real data)] --> Sync[Search sync]
    Sync --> ES[(Elasticsearch<br/>search copy)]
    User[User] --> UI[Customer Success UI]
    UI --> API[Backend API]
    API --> ES
    ES --> API
    API --> UI
```

## Read in this order

1. [Important Elasticsearch ideas](01-important-concepts.md)
2. [Moving data from MongoDB](02-mongodb-sync.md)
3. [Global and module search](03-search-and-navigation.md)
4. [Recommended Customer Success design](04-customer-success-design.md)

## Main recommendation

Use one shared Customer Success search index. Store one search document for every objective, success path, and action item. Use `module_name` to show which module the result belongs to and `tenant_id` to identify the tenant.

Global search searches every type. A module search uses the same index but limits results to one type.

```mermaid
flowchart TB
    Index[(Customer Success search index)]
    Index --> Objectives[Objectives]
    Index --> Paths[Success Paths]
    Index --> Actions[Action Items]

    Global[Global search] -->|all types| Index
    Module[Module search] -->|one type| Index
```

Keep the first version simple. Create separate indices only when modules become very different or very large.

## Simplest implementation

```mermaid
flowchart TB
    Mongo[(MongoDB)] -->|change event| Queue[Kafka or AWS SQS]
    Queue --> Worker[Search worker]
    Worker --> Index[(One Elasticsearch index)]
    Index --> API[Backend Search API]
    API --> Search[Global and module searches]
```

The application already uses MongoDB, Kafka, AWS SQS, FastAPI, Redis, and event-driven services, so this architecture should feel familiar. Elasticsearch itself is the new part.

The first version needs:

1. Define common searchable fields for Objectives, Success Paths, and Action Items.
2. Copy existing MongoDB data into one Elasticsearch index.
3. Publish events when records are created, updated, or deleted.
4. Build a worker that updates the matching Elasticsearch document.
5. Create one backend search endpoint.
6. Apply tenant, permission, and module filters.
7. Return `module_name` and `record_id` for navigation.
8. Add retries and a way to rebuild the index.

## What is easy

- Searching titles and descriptions.
- Filtering by module, tenant ID, owner, or status.
- Ranking title matches above description matches.
- Showing highlighted matching text.
- Redirecting to detail pages using the result type and IDs.

## What requires care

- Preventing one tenant from seeing another tenant's data.
- Keeping MongoDB and Elasticsearch synchronized.
- Handling deleted records.
- Retrying failed updates without creating duplicates.
- Rebuilding the complete index safely.
- Accepting a short delay before changes appear in search.
- Applying the same permissions used by normal module APIs.
