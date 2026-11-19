# 1. Important Elasticsearch Ideas

## Source of truth

MongoDB owns the real data. All creates and updates go to MongoDB first. Elasticsearch is only used to find records quickly.

If Elasticsearch data is lost, rebuild it from MongoDB.

## Index and document

An **index** is a searchable collection. A **document** is one searchable record inside it. For example, an objective in MongoDB becomes one smaller objective document in Elasticsearch.

Store only what search needs:

- record ID and module name;
- tenant ID;
- title and description;
- status and owner;
- updated date.

## Mapping

A mapping tells Elasticsearch what each field means.

```mermaid
flowchart LR
    Text[Text fields<br/>title and description] --> Words[Search by words]
    Exact[Exact fields<br/>tenant, status and type] --> Filters[Filter and group]
    Date[Date fields<br/>updated date] --> Sort[Sort by date]
```

Use text fields for human sentences. Use exact fields for IDs, module types, statuses, and filters.

## Search score

Elasticsearch gives each result a relevance score. A simple order is enough:

1. Exact title match.
2. Title contains the words.
3. Description matches.
4. If scores are close, show the most recently updated item first.

## Near-real-time search

A saved MongoDB change may take a short time to appear in search. This is normal because Elasticsearch updates happen in the background.

## Terms worth knowing

| Term | Simple meaning |
|---|---|
| Index | Collection of searchable documents |
| Document | One searchable record |
| Mapping | Rules describing each field |
| Relevance | How closely a result matches the search |
| Filter | Exact limit such as tenant, module, or status |
| Highlight | Matching text shown in the result |
| Alias | Stable name that can point to a rebuilt index |

Shards, replicas, and cluster sizing matter later when data and traffic grow. They do not need to be the focus of the first version.
