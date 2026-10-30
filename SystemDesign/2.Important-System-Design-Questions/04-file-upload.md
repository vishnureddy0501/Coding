# 04 — Design a File Upload Service ★★★★

Example: users upload resumes, PDFs, profile images, or videos. We will store the actual file in **S3/object storage**, not in PostgreSQL/MongoDB.

## Before starting: functional vs non-functional requirements

Ask two different questions:

| Type | Simple meaning | Question to ask yourself |
| --- | --- | --- |
| Functional requirement | **What should the user/system be able to do?** | “What features must work?” |
| Non-functional requirement | **How well or under what limits should it work?** | “How fast, reliable, secure, and scalable must it be?” |

Examples for this problem:

```text
Functional:     User uploads, downloads, and deletes a PDF.
Non-functional: A 1 GB upload must not crash the API; private PDFs stay private.
```

In an interview, first list user actions as functional requirements. Then add only the important quality goals as non-functional requirements. Do not write components such as “use Redis” or “use S3” as requirements; those are design choices you make later.

## 1. Functional requirements

- A signed-in user can upload a file.
- User can see upload/processing status.
- User can download/view their private file.
- Process the file after upload: virus scan, thumbnail, PDF text extraction, etc.
- User can delete their file.

## 2. Non-functional requirements

- Upload must not consume memory/bandwidth of API servers.
- Private files must be accessible only to the right user.
- Large files should upload reliably, even if the network drops.
- Processing must not delay the upload response.
- Files should be durable; metadata should not be lost.

## 3. First architecture

```text
1. Browser → Upload API: “Can I upload this file?”
2. Upload API → DB: create file row with status = uploading
3. Upload API → Browser: short-lived S3 presigned upload URL
4. Browser ───────────────────────────────→ S3: upload bytes directly
5. S3 → Queue → Worker: “object created” event
6. Worker → DB: status = ready or failed

Browser → API: GET /files/{fileId} → sees uploading / processing / ready

Download: Browser → API authorization → short-lived signed download URL → S3
```

**Main idea:** your API gives permission, but the browser sends the large file directly to S3. FastAPI never needs to hold a 1 GB video in memory.

## 4. What is S3 doing here?

Treat S3 as a durable file storage service with a simple API:

```text
bucket = top-level storage container
object = one file stored in the bucket
object key = its path/name, for example users/u1/f_123.pdf
```

When the browser uses a valid presigned URL, S3 checks the URL's permission and expiry, stores the bytes under that key, and returns a success HTTP response (usually `200`/`204`). If you configure an S3 event notification, S3 also sends an **object created** event.

Your backend does **not** receive the file bytes and does not automatically know the upload succeeded. Configure S3 to send the object-created event to a queue. A worker consumes it, checks the object, and updates your database.

```text
Browser uploads file ──> S3 stores object ──> S3 event ──> queue ──> worker ──> DB
       knows upload request succeeded                           backend now knows
```

## 5. How browser and backend know the status

### Browser knows

```text
1. Browser uploads directly to S3 using uploadUrl.
2. S3 responds success → browser knows bytes reached S3.
3. Browser calls GET /files/{fileId} every few seconds.
4. API returns: uploading → processing → ready / failed.
```

S3 upload success means **storage succeeded**. It does not mean virus scanning or PDF extraction is finished. The UI should show “Processing…” until your API says `ready`.

### How does the frontend know the complete file reached S3?

The frontend waits for the response to its direct upload request:

```text
Frontend uploads complete file → S3
                              ↓
                   S3 returns HTTP 200/204
                              ↓
             frontend knows S3 stored the complete file
```

For a normal single upload, S3 returns success only after it receives and stores the full file.

For a large multipart upload:

```text
1. Frontend uploads every part to S3.
2. Frontend calls Complete Multipart Upload.
3. S3 finalizes the object from those parts.
4. S3 returns success → frontend treats upload as complete.
```

This is only the frontend/UI signal. The S3 event and worker still verify/process the object before your backend marks the file `ready`.

Later, replace polling with WebSocket/SSE if you need instant updates. Polling is simplest at first.

### Backend knows

```text
1. API creates DB row: status = uploading.
2. S3 stores object and places an object-created event on the queue.
3. Worker receives event and uses the object key to find the DB row.
4. Worker checks object metadata/size, scans and processes it.
5. Worker updates DB: processing → ready / failed.
```

The event can be delayed or delivered more than once. The worker must be idempotent: if the file is already `ready`, it safely does nothing.

### What if no event arrives?

Run a cleanup/reconciliation job for old `uploading` rows:

```text
Does the object exist in S3?
  yes → put/retry a processing job
  no  → mark upload failed or deleted
```

This protects you when the user abandons upload or an event/worker has a temporary problem.

## 6. API and data model

```http
POST /uploads/presign
{
  "filename": "resume.pdf",
  "contentType": "application/pdf",
  "sizeBytes": 240000
}
→ { "fileId": "f_123", "uploadUrl": "...", "storageKey": "users/u1/f_123.pdf" }

GET /files/{fileId}
GET /files/{fileId}/download-url
DELETE /files/{fileId}
```

```text
files
├── id
├── owner_id
├── storage_key             # S3 object key; not the file bytes
├── original_filename
├── content_type
├── size_bytes
├── checksum                # optional: detect corruption/duplicate upload
├── status                  # uploading | processing | ready | failed | deleted
├── created_at, deleted_at
└── failure_reason          # nullable
```

The database stores metadata. S3 stores the actual bytes.

## 7. Upload flow in simple steps

```text
Browser asks API for upload URL
    ↓
API checks login, file type, max size, and rate limit
    ↓
API creates files row: uploading
    ↓
Browser uploads directly to S3 using a short-lived URL
    ↓
S3 completion event puts a message on queue
    ↓
Worker validates/processes file, then marks it ready
```

For a resume app:

```text
uploading → processing → ready
                       └→ failed (virus / invalid PDF / extraction error)
```

For very large files, use S3 multipart upload: the browser uploads parts separately and can retry only the failed part.

## 8. Important edge cases

| Case | Handle it like this |
| --- | --- |
| User gets upload URL but never uploads | A cleanup job marks old `uploading` rows failed/deleted. |
| Browser retries presign API | Return/reuse the same file record when the idempotency key matches. |
| Upload finishes but event is delayed | Keep status `uploading`; worker/reconciliation can check S3 after a timeout. |
| Same S3 event arrives twice | Worker must be idempotent: if file is already `ready`, do nothing. |
| User downloads another user's file | API checks `owner_id` before creating signed download URL. |
| File is too large or wrong type | Reject before generating upload URL; also validate after upload. |
| User deletes during processing | Mark deleted; worker checks status before final update; asynchronously remove S3 object. |

## 9. Security and reliability checklist

- Generate storage keys on the backend. Do not let users choose arbitrary S3 paths.
- Presigned upload URL should expire quickly and allow only the expected content type/size.
- Check file size/type before upload and inspect actual file content after upload; filename alone is not trustworthy.
- Virus-scan untrusted files before making them downloadable to others.
- Keep bucket private; expose files through signed download URLs.
- Queue slow processing. Retry temporary worker failures with backoff; send permanently failing jobs to a DLQ.
- Add lifecycle rules to delete old temporary/soft-deleted objects and move archival files to cheaper storage.

## 10. Good interview answer

> I store metadata in the database and file bytes in S3. The API authenticates the user and issues a short-lived presigned upload URL, so the client uploads directly to S3 rather than through application servers. An S3 completion event triggers asynchronous processing through a queue and worker. Private download requests are authorised by the API and use short-lived signed URLs.

## Quick check

**How does the backend know upload finished if the browser uploads directly to S3?**  
S3 sends an object-created event to a queue; a worker processes the event and updates the file row.

**Why is S3 better than sending large files through FastAPI?**  
The browser transfers bytes directly to scalable object storage; API servers only authorise and coordinate the upload.
