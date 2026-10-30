# 08 — Files, search, and real-time updates

## File uploads: use object storage

```text
Browser → API asks for presigned upload URL
Browser → S3 uploads file directly
API → stores file metadata in DB
```

Do not send large files through API servers unless needed. API servers should store metadata such as owner, filename, S3 key, content type, and status.

Use presigned URLs for controlled upload/download without making your bucket public.

## Search is not a normal database query

For simple filtering, SQL/Mongo indexes are enough.

For typo tolerance, relevance ranking, autocomplete, and full text across large data, use OpenSearch/Elasticsearch.

```text
PostgreSQL is source of truth
       ↓ event/outbox
Search index is updated asynchronously
```

Search may be slightly stale; that is usually acceptable.

## WebSocket vs SSE vs polling

| Need | Choose |
|---|---|
| Client asks occasionally | HTTP polling |
| Server pushes one-way updates | SSE |
| Two-way live chat/collaboration | WebSocket |

With multiple WebSocket servers, use Redis Pub/Sub or a message broker so a message reaches the server holding the recipient’s connection.

## CDN

A CDN caches static files near users:

```text
User → CDN → S3/origin
```

Use it for images, JS/CSS bundles, downloads, and videos—not private changing database data by default.

## Check yourself

1. Why upload directly to S3 instead of through FastAPI?
2. Why should search index not be your source of truth?
3. When do you need Redis Pub/Sub with WebSockets?

### Answers

1. It avoids consuming API bandwidth/memory and scales file transfer separately.
2. Index updates can lag or fail; the main database owns correct data.
3. When users can connect to different WebSocket servers.

## Practice: resume upload and search

**Question:** Users upload resumes, then recruiters search candidates by skill.

**Answer:** Browser uploads resume to S3 using a presigned URL. API stores candidate/file metadata in PostgreSQL. A worker extracts text and publishes a search-index update. Recruiter search reads OpenSearch; candidate profile details come from PostgreSQL.
