# 2. Moving Data from MongoDB to Elasticsearch

## Recommended flow

Do not make the user wait for Elasticsearch when saving a record. Save to MongoDB, publish a small event, and update Elasticsearch in the background.

```mermaid
sequenceDiagram
    participant User
    participant API as Backend API
    participant Mongo as MongoDB
    participant Queue as Event Queue
    participant Worker as Search Worker
    participant ES as Elasticsearch

    User->>API: Save an objective
    API->>Mongo: Save real data
    Mongo-->>API: Saved
    API->>Queue: Objective changed
    API-->>User: Success
    Queue->>Worker: Process change
    Worker->>Mongo: Read latest objective
    Mongo-->>Worker: Current data
    Worker->>ES: Add or replace search document
```

The event only needs the record ID, tenant ID, and module name. The worker reads the latest MongoDB record so an older event does not overwrite newer data.

Kafka or AWS SQS can be used as the queue. Use whichever one the application already supports.

## Create, update, and delete

```mermaid
flowchart LR
    Change{MongoDB change}
    Change -->|Create| Upsert[Add search document]
    Change -->|Update| Upsert
    Change -->|Delete| Delete[Remove search document]
    Upsert --> ES[(Elasticsearch)]
    Delete --> ES
```

Use the MongoDB record ID as the Elasticsearch document ID. Processing the same event again then updates the same document instead of creating duplicates.

## First data load and rebuild

```mermaid
flowchart LR
    Mongo[(MongoDB)] --> Batch[Read small batches]
    Batch --> Shape[Keep searchable fields]
    Shape --> ES[(New search index)]
    ES --> Check[Check counts and sample results]
```

Use this flow for the first data load and whenever the search index needs to be rebuilt.

## Failed updates

If Elasticsearch is temporarily unavailable:

- keep the MongoDB save successful;
- retry the search event;
- record events that keep failing;
- allow the index to be rebuilt from MongoDB.

The main product should continue working. Only search may be briefly delayed or unavailable.
