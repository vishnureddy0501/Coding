# 3. Global Search, Module Search, and Navigation

## One search flow

All searches should pass through the backend. The frontend should not contact Elasticsearch directly.

```mermaid
flowchart LR
    User[User enters search text] --> UI[Search UI]
    UI --> API[Backend Search API]
    API --> Auth[Add tenant and permission filters]
    Auth --> ES[(Elasticsearch)]
    ES --> Results[Ranked results]
    Results --> API
    API --> UI
```

This keeps permissions safe and gives every page the same search behavior.

## Global search

Global search looks across objectives, success paths, and action items for the current tenant.

```mermaid
flowchart TB
    Search[Global search text] --> Index[(Shared search index)]
    Index --> Objectives[Objective results]
    Index --> Paths[Success Path results]
    Index --> Actions[Action Item results]
```

The UI can show one mixed list or group the results by module. Each result should show its module name, title, and a short matching text.

## Searches inside modules

Module searches use the same index and search rules. They only add a module filter.

```mermaid
flowchart LR
    ObjectivePage[Objectives page] -->|module: Objectives| Index[(Shared index)]
    PathPage[Success Paths page] -->|module: Success Paths| Index
    ActionPage[Action Items page] -->|module: Action Items| Index
```

This prevents every module from building different search logic.

## Opening the correct detail page

The backend returns the module name and record ID for each result. The module name has a readable value such as `Objectives`, `Success Paths`, or `Action Items`.

```mermaid
flowchart LR
    Click[User clicks result] --> Type{Module name}
    Type -->|objective| Objective[Objective details]
    Type -->|success path| Path[Success Path details]
    Type -->|action item| Action[Action Item details]
```

| Module name | Information needed to open the page |
|---|---|
| Objective | Objective record ID |
| Success Path | Success-path record ID |
| Action Item | Action-item record ID |

Prefer returning a route key and IDs instead of saving a full URL in Elasticsearch. The frontend uses those values to select its route. If frontend URLs change later, search documents do not need to be rebuilt.

## Click flow

```mermaid
flowchart TD
    A[User searches] --> B[Search API returns results]
    B --> C[Each result contains module name and record ID]
    C --> D[User clicks a result]
    D --> E[Frontend selects the correct detail page]
    E --> F[Detail API reads the latest record from MongoDB]
    F --> G[Frontend displays the current details]
```

Elasticsearch helps find the record. The detail page loads the latest record from MongoDB.
