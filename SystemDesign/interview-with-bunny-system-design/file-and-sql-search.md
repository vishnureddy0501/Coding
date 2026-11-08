# Fast Search Across Files and SQL Data

Two inputs, one search experience:

- Upload many PDF, DOCX, and text files; search their names and contents.
- Search existing SQL records using text, filters, and sorting.
- Display matching results quickly, then open the selected file or record.

No file version history or extra document-management features.

## 1. The main idea

**Keep original data in storage/SQL. Put a searchable copy of selected fields in OpenSearch.**

| Part | Stores / does what? |
| --- | --- |
| S3 | Original file bytes. |
| SQL database | File details, processing status, and existing business records. |
| Workers | Extract file text and prepare searchable records. |
| OpenSearch | Text, filter fields, and result summaries for fast search. |
| FastAPI | Upload permission, search requests, and authorized opening/downloading. |

Do not open every file or scan every SQL row each time someone searches.

## 2. High-level architecture

```mermaid
flowchart TB
    U["Frontend"] -->|Request upload URL| API["FastAPI"]
    API -->|Save file details| SQL[("SQL database")]
    U -->|Upload directly| S3[("S3 file storage")]
    S3 -->|Upload completed event| Q["Queue"]
    Q --> W["Text extraction workers"]
    W -->|Searchable text and fields| INDEX[("OpenSearch")]
    W -->|Processing status| SQL

    SQL -->|Committed record changes| IW["Record indexing workers"]
    IW --> INDEX

    U -->|Search text and filters| API
    API -->|Query| INDEX
    INDEX -->|Matching summaries| API
    API -->|Small result page| U
```

Uploads, extraction, and searching scale separately. A slow PDF should not slow down everyone's search.

## 3. File upload → searchable file

```text
1. FastAPI creates fileId and a short-lived upload URL.
2. Browser uploads directly to S3.
3. Completed upload creates a queue event.
4. Worker reads the file and extracts text.
5. Worker indexes text plus file details in OpenSearch.
6. The file becomes searchable; UI shows Ready.
```

Large files use multipart upload so failed parts can retry. Upload bytes do not pass through FastAPI. [S3 upload URLs](https://docs.aws.amazon.com/AmazonS3/latest/userguide/PresignedUrlUploadObject.html)

| File | Extraction |
| --- | --- |
| Text-based PDF | Extract its embedded text. |
| DOCX | Extract paragraphs and supported tables. |
| TXT | Decode and read text. |
| Scanned PDF/image | OCR: recognize text from the image. Run in a separate, slower worker pool. |

Show `uploading → processing → ready / failed`. Upload success alone does not mean searchable. Unsupported or password-protected files should show a clear processing result.

Extract in bounded pages/chunks. Very large files can produce page-level search entries; results show the file name and matching page. Do not put unlimited file text into one index entry.

## 4. How does text search become fast?

OpenSearch builds an **inverted index**: a lookup from words to matching entries.

```text
invoice → file-10, file-25, record-80
refund  → file-25, record-12

Search "invoice" → look up matching entries directly
```

| Field type | Example | Purpose |
| --- | --- | --- |
| `text` | Title, extracted content, description | Search words and rank matches. |
| `keyword` | File type, status, category, owner ID | Exact filters. |
| Date / number | Created date, amount | Range filters and sorting. |

Give title matches more weight than body matches. Choose searchable/filterable fields explicitly; do not index every SQL column or create a new field for every arbitrary attribute.

## 5. Searching and filtering SQL data

### Simple structured queries: SQL may already be enough

Example: “open orders with amount above 10,000.”

```sql
SELECT id, title, status, amount
FROM orders
WHERE status = 'open' AND amount >= 10000
ORDER BY amount, id
LIMIT 20;
```

Use indexes matching common filters/sorts, and cursor pagination for later pages. For example, test an index beginning with `status, amount, id` for this query.

SQL can also perform indexed text search. PostgreSQL supports full-text search with GIN indexes; a separate search engine is not required for every table. [PostgreSQL text search](https://www.postgresql.org/docs/current/textsearch-indexes.html)

### Large text search across files and SQL: use OpenSearch

Example: “find refund-related records, status open, created this month.”

```text
Existing SQL rows
      ↓ Initial import in pages
Selected fields become searchable index entries
      ↓ Later committed inserts / updates / deletes
Workers update the corresponding index entries
```

Store a searchable, flattened representation: `recordId + title + description + status + amount + date`. Keep the real row in SQL.

Use an outbox saved with SQL changes, or change-data capture—a stream of committed database changes—to drive indexing. Do not independently save SQL and call OpenSearch in the same request without recovery for partial failure.

Index selected related fields together when useful. If a joined value changes, update affected search entries too. Do not run expensive joins for every keystroke.

**SQL remains the source of truth. The search copy can be slightly delayed.** Use SQL for transactions or filters that must reflect the latest committed state immediately.

## 6. Data and APIs

| Data | Important fields |
| --- | --- |
| SQL `files` | `fileId`, name, storage key, type, size, owner, processing status. |
| Existing SQL tables | Original business records; keep their existing IDs. |
| OpenSearch entries | `entryId`, `sourceType`, `sourceId`, title, content, filter fields, access fields, optional page number. |

`sourceType` is `file` or `record`. `sourceId` points back to the original. Use unique entry IDs such as `file-10-page-3` or `order-80` so repeated indexing replaces the same entry.

| API | Purpose |
| --- | --- |
| `POST /files/upload-url` | Create file metadata and return an upload URL. |
| `GET /files/{id}` | Read processing state and file details. |
| `POST /search` | Accept text, allowed filters, sort, and page cursor. |
| `GET /files/{id}/download-url` | Check access and return a temporary download URL. |
| `GET /records/{id}` | Read the latest permitted SQL record. |

Example search body:

```json
{
  "text": "refund",
  "sourceType": "record",
  "filters": { "status": "open", "amountMin": 10000 },
  "sort": "relevance",
  "limit": 20
}
```

Apply text matching and exact/range filters **together inside OpenSearch**. Filtering a small returned page afterwards gives incomplete pages and incorrect counts. [Combined search/filter queries](https://docs.opensearch.org/latest/query-dsl/compound/bool/)

## 7. Low-level search and display flow

```mermaid
sequenceDiagram
    participant U as Frontend
    participant A as FastAPI
    participant S as OpenSearch
    participant D as SQL or file storage

    U->>A: Text, filters, sort and cursor
    A->>A: Validate filters and enforce access scope
    A->>S: Search matching text with filters
    S-->>A: IDs, titles, snippets and next cursor
    A-->>U: Authorized result summaries
    U->>U: Render one small page
    U->>A: Open selected result
    A->>D: Check current access and fetch source
    A-->>U: Record details or file download URL
```

For fast display:

- Keep title, file type, date, and a short matching snippet in search results.
- Avoid fetching every source record separately just to build a result list.
- Debounce typing, cancel stale requests, and display only the newest response.
- Fetch file bytes/full record details only when opened.
- Use cursor pagination. For large stable result sets, OpenSearch supports `search_after` with a point-in-time search view and a unique sort tiebreaker. This is for pagination, not file version history. [Pagination](https://docs.opensearch.org/latest/search-plugins/searching-data/paginate/)

Apply access rules to search results as well as downloads. If indexed permissions might be stale, check current access before exposing snippets. Escape highlighted text before rendering it in the browser.

## 8. Scale and failures: essentials only

| Problem | Solution |
| --- | --- |
| Many concurrent uploads | Direct S3 uploads with bounded client concurrency. |
| Processing backlog | Add extraction workers; isolate slow OCR work. |
| High indexing volume | Bulk index bounded batches; do not force an index refresh after every file. |
| Many searches | Add search replicas/capacity; partition the index into a measured number of shards. |
| Repeated upload/change event | Stable IDs, idempotent workers, and bounded retries. |
| Updates arrive out of order | Serialize indexing per source record or use source ordering information; do not let an old task restore stale data. |
| SQL saved but indexing failed | Retry durable change work; reconcile missing entries. |
| Deleted source | Remove its index entries; recheck source existence when opening. |
| New file not visible yet | Keep Processing until indexing is confirmed searchable; do not promise instant search after upload. |
| Search engine unavailable | Report temporary search failure; uploads/SQL records remain safe for later indexing. |

Track search latency, extraction/indexing backlog, failed files, and delay between source changes and search visibility. Cache only with the query, filters, sort, cursor, and access scope in the key.

> Interview answer: “Files upload directly to S3. Workers extract their text into OpenSearch. Selected SQL fields enter the same search layer through recoverable change processing. Search and filters run together in the index, returning small summaries for fast display. Original files and SQL records remain the source of truth.”
