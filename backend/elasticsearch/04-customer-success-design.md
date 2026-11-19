# 4. Recommended Customer Success Design

## Common search document

Use the same common fields for every module.

| Field | Why it is needed |
|---|---|
| Record ID | Identifies the original MongoDB record |
| Module name | Identifies Objectives, Success Paths, or Action Items |
| Tenant ID | Identifies and filters the tenant |
| Title | Main searchable text |
| Description | Additional searchable text |
| Status | Supports filtering and display |
| Owner | Supports filtering and display |
| Updated date | Supports sorting |

Modules may add a small number of useful fields, but keep the common shape consistent.

## Complete architecture

```mermaid
flowchart LR
    subgraph WriteFlow[Write and sync flow]
        direction TB
        subgraph Product[Customer Success Product]
            Objectives[Objectives]
            Paths[Success Paths]
            Actions[Action Items]
        end

        API[Backend API]
        Queue[Kafka or AWS SQS]
        Worker[Search worker]
        Mongo[(MongoDB)]

        Product --> API
        API -->|all real writes| Mongo
        API -->|change events| Queue
        Queue --> Worker
        Worker -->|read latest data| Mongo
    end

    subgraph SearchFlow[Search flow]
        direction TB
        SearchUI[Global and module searches]
        SearchAPI[Search API]
        Index[(Shared search index)]

        SearchUI -->|search request| SearchAPI
        SearchAPI -->|tenant + permissions + text| Index
    end

    Worker -->|update search data| Index
```

## Security

Every search must use the tenant ID from the signed-in user's trusted session or token. Do not trust a tenant ID sent freely by the frontend.

Apply permissions before returning results. A user must not discover a record through search if they cannot open it normally.

```mermaid
flowchart LR
    Request[Search request] --> Tenant[Tenant filter]
    Tenant --> Permission[Permission filter]
    Permission --> Search[Text search]
    Search --> Safe[Allowed results only]
```

## Simple operating rules

- MongoDB is always the source of truth.
- Elasticsearch contains only searchable fields.
- One shared index is enough for the first version.
- Every document has a tenant ID and module name.
- Every result contains IDs needed for navigation.
- Detail pages read current data from MongoDB.
- Search updates happen in the background.
- Failed updates are retried.
- The complete index can be rebuilt from MongoDB.
- Search failure must not stop normal Customer Success work.

## When to split the index

Do not split it early. Consider separate indices only when:

- one module becomes much larger than the others;
- modules need very different search fields;
- modules have very different access rules;
- they need separate performance or retention settings.

Until then, one index keeps global search and module search easy to understand.
