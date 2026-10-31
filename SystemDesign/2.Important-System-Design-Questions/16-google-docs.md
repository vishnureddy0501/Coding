# 16 — Design Google Docs ★★★★★

Design a document editor where several users can type together and see each other's changes.

The hardest problem is simple to state:

> If two people edit at the same time, everyone must eventually see the same correct document.

## 1. Requirements

### Must have

- Create and edit a document.
- Share it as viewer or editor.
- Show edits to collaborators in real time.
- Autosave every accepted edit.
- Reconnect without losing or duplicating edits.
- Keep version history.

### Quality goals

- Local typing feels instant.
- Remote edits appear quickly, usually within a few hundred milliseconds.
- An acknowledged edit is never lost.
- The system supports many documents and active users.

Comments, images, advanced formatting, and long-term offline editing can be discussed later.

## 2. High-level design

```text
Browser
  ├── HTTP ───────→ API service ───────→ Metadata database
  │                  documents, sharing    PostgreSQL
  │
  └── WebSocket ──→ Collaboration server
                       ├──→ Operation log
                       ├──→ Snapshot storage
                       └──→ Presence/pub-sub
```

### Why two connections?

- **HTTP** is good for creating, opening, renaming, and sharing documents.
- **WebSocket** stays open, allowing edits to travel in both directions immediately.

## 3. Store operations, not the whole document

Do not upload the entire document after every key press. Send a small operation:

```json
{
  "operationId": "op-123",
  "documentId": "doc-42",
  "baseRevision": 10,
  "type": "insert",
  "position": 5,
  "text": "hello"
}
```

- `operationId` prevents a retry from applying the same edit twice.
- `baseRevision` tells the server which document version the user edited.
- The server assigns the next revision after accepting the edit.

Ordering is needed only inside one document, not across the entire system.

## 4. The main problem: concurrent edits

Suppose two users edit revision 10 at the same time:

```text
Document: CAT
User A inserts S at position 0
User B inserts R at position 0
```

Last-write-wins would lose one edit. We need a merge algorithm.

Two common choices are:

- **OT (Operational Transformation):** adjust a stale operation based on edits accepted before it.
- **CRDT:** give content stable IDs so independently created edits merge consistently.

For a server-centered design, choose **OT**. It is compact and the server provides one clear order. CRDT is attractive when long offline editing is a primary requirement, but it uses more metadata and is harder to explain.

In production, use a proven OT or CRDT library. Do not invent the merge rules yourself.

## 5. Edit flow

```text
1. User types; the browser updates its screen immediately.
2. Browser sends the operation through WebSocket.
3. Server verifies that the user is an editor.
4. Server compares baseRevision with the latest revision.
5. If stale, OT transforms the operation against newer edits.
6. Server writes the operation to the durable log.
7. Server assigns a new revision and acknowledges the sender.
8. Server broadcasts the accepted operation to collaborators.
```

Persist before acknowledging. Otherwise, the server could say “saved” and then crash before storing the edit.

## 6. Snapshots and operation log

Replaying every edit ever made would be slow. Store both:

```text
Snapshot at revision 1000
+ operations 1001 to 1012
= current document at revision 1012
```

- The **operation log** provides durability and history.
- A **snapshot** is a complete document at a known revision.
- A background worker periodically creates a new snapshot.
- Old operations may be archived after the snapshot is safely stored.

When opening a document, return the latest snapshot plus operations after it.

## 7. Reconnects and retries

A client may send an operation and lose its connection before receiving the reply.

On reconnect, it sends:

- its last known server revision;
- any unacknowledged operations;
- the same operation IDs used previously.

The server sends missing operations and ignores operation IDs already applied. This makes retries **idempotent**—safe to repeat.

If the client is extremely old, sending a fresh snapshot can be simpler than replaying a huge operation history.

## 8. Data model

```text
Document
- document_id
- title
- owner_id
- latest_revision
- latest_snapshot_revision
- snapshot_location

Permission
- document_id
- user_id
- role: owner | editor | viewer

Operation
- document_id
- revision
- operation_id
- actor_id
- base_revision
- payload
- created_at
```

Important uniqueness rules:

```text
(document_id, revision) is unique
(document_id, operation_id) is unique
```

PostgreSQL works well for metadata and permissions. Large snapshots can live in object storage. A durable distributed log can store high-volume operations.

## 9. Scaling

Route every edit for the same document to the same collaboration owner at a given time:

```text
owner = hash(document_id) % number_of_partitions
```

That owner assigns document revisions in order. Different documents can be processed independently on different servers.

### Hot documents

A normal document has only a few users. A famous document may have thousands of viewers, so one server should not maintain every connection.

```text
Editors
   ↓
One document leader             Keeps edit order correct
   ↓
Pub-sub                         Copies each accepted edit
   ↓
Many WebSocket gateways         Each gateway serves some viewers
   ↓
Thousands of viewers
```

The **document leader** is the single writer for that document. It orders edits, assigns revisions, and stores them. Having one leader avoids conflicting revision numbers.

The leader does not send an update separately to every viewer. It publishes the update once, and multiple WebSocket gateways fan it out to their connected users.

Important protections:

- Limit the number of active editors; most users can be viewers.
- Batch frequent cursor and presence updates.
- Drop old cursor updates when the system is busy.
- Buffer a slow client only briefly, then send a fresh snapshot or disconnect it.
- Cache the latest snapshot so new viewers do not overload the leader.

Text edits and cursor updates have different importance:

```text
Text edit     → must be ordered and stored
Cursor update → temporary; safe to drop
```

The single leader can eventually become a write bottleneck. Splitting one document across writers is difficult because edits still need a common order. A practical system limits editing rates and moves the document to a stronger dedicated leader before attempting complex multi-writer designs.

## 10. Permissions and security

- Authenticate when HTTP or WebSocket connections are opened.
- Authorize every edit on the server; never trust the UI.
- Recheck access when permissions change.
- Use short-lived collaboration tokens.
- Limit operation size and editing rate.
- Encrypt traffic and stored documents.

## 11. Important failures

| Failure | Response |
| --- | --- |
| Duplicate operation | Ignore it using `operationId` |
| Client disconnect | Reconnect from last known revision |
| Collaboration server crash | Rebuild state from snapshot and operation log |
| Slow client | Buffer briefly, then resync or disconnect |
| Database unavailable | Do not acknowledge an edit that is not durable |
| Permission revoked | Reject new operations and close editing access |

## 12. What to monitor

- Time for an edit to be acknowledged.
- Time for collaborators to receive an edit.
- WebSocket connection count.
- Failed reconnects and duplicate operations.
- Operation-log and snapshot failures.
- Hot documents and slow clients.

## Interview summary

Explain the design in this order:

1. Use HTTP for document management and WebSockets for live editing.
2. Send small operations rather than the complete document.
3. Use OT to merge concurrent edits and one ordered revision stream per document.
4. Persist an operation before acknowledging it.
5. Combine snapshots with an operation log for fast loading and history.
6. Use operation IDs and revisions for safe reconnects.
7. Partition by document ID and separate durable edits from temporary presence.

The key sentence to remember is:

> Each document has an ordered, durable stream of idempotent edits; OT merges concurrent changes, and snapshots make loading fast.
