# Google Docs — NeetCode Revision Notes [Don't follow interview with bunny for this]

Source: [Design Google Docs — NeetCodeIO](https://www.youtube.com/watch?v=9JKBlkwg0yM). Covers the full video, including the section after your **35:23** link. Uses **version** to mean an accepted edit's position in the document history.

## 1. What problem are we solving? · 0:00–3:55

Multiple people edit the same document. Everyone should quickly see the same text, without one person's typing overwriting another's.


## 2. WebSocket rooms · 3:55–7:05

A WebSocket stays connected and carries messages in both directions. A **room** is the set of users editing one document.

```mermaid
flowchart LR
    A["Alice"] --> R1["Room: document 1"]
    B["Bob"] --> R1
    C["Charlie"] --> R2["Room: document 2"]
    R1 -->|Alice edit| B
```

The demo keeps `roomId → set of connections` in memory:

- Connect: join the room; create it if needed.
- Message: send only to other connections in that room. Do not echo the edit to its sender.
- Disconnect: remove the connection; remove the room when empty.

This demonstrates broadcasting, not conflict handling or saving. A real editor still confirms that the sender's edit was saved.

## 3. Requirements · 7:05–12:44

| Type | Important points |
| --- | --- |
| Features | Create/read/update/delete documents; edit together; see changes immediately; show cursor positions. |
| Quality | Durable storage, low delay, and identical final text on all clients. |
| Video assumptions | Up to **100 simultaneous users per document**, roughly **200 ms** update delay, and **100 KB average document size**. These are design assumptions, not current Google limits. |
| Outside the main scope | Authentication, comments, sharing permissions, and offline access. |

Updating a title is different from editing content. Cursor positions help people avoid editing the same place, but do not solve conflicting edits.

Millions of documents can be spread across servers. The harder question is how many people edit **one** document at once.

## 4. APIs · 12:44–14:45

| API | Purpose |
| --- | --- |
| `POST /api/documents` | Create an empty document and its details. |
| `GET /api/documents/{id}` | Load document details/content. |
| `PATCH /api/documents/{id}` | Change the title or other document details. |
| `DELETE /api/documents/{id}` | Delete a document. |
| `WS /api/documents/{id}/collaborate` | Send edits and receive others' edits/cursor updates. |

An API gateway can route HTTP requests and WebSocket connections to different services, even when their URL paths look similar. The interview focus is editing behavior, not exhaustive endpoint naming.

## 5. High-level architecture · 14:45 onward

```mermaid
flowchart TB
    C["Browser clients"] -->|HTTP| G["API gateway / load balancer"]
    C <-->|WebSocket| G
    G --> DOC["Document service"]
    G <-->|Route by document ID| EDIT["WebSocket / edit service"]
    DOC --> META[("Document details DB")]
    DOC -->|Fetch recent edits| LOG[("Edit database")]
    EDIT -->|Save small edits| LOG

    C -->|Read complete document copy| CDN["CDN"]
    CDN --> BLOB[("Object storage")]

    EDIT -->|Room becomes empty| Q["Optional job queue"]
    Q --> W["Compaction worker"]
    LOG -->|Saved edits| W
    BLOB -->|Previous complete copy| W
    W -->|Updated complete copy| BLOB
```

| Part | Why it exists |
| --- | --- |
| Document service | Handles document creation, deletion, and details such as titles. |
| WebSocket/edit service | Keeps rooms, handles edits, applies OT, and sends live changes. |
| Object storage | Stores complete document files, including potentially large ones. |
| CDN | Caches complete copies for faster reads; it does not process live edits. |
| Edit database | Quickly stores small changes instead of rewriting complete files. |
| Queue and worker | Combine saved edits into a complete copy outside the typing request. |

These are logical responsibilities; document details and edits do not necessarily need separate database deployments.

## 6. Why send edits instead of whole documents? · 17:00–23:00

| Approach | Problem / benefit |
| --- | --- |
| Upload the whole document after every change | Wastes bandwidth, rewrites a large object, and can overwrite someone else's changes. |
| Send only `insert(position, text)` or `delete(position, length)` | Small and fast, but positions become wrong when another edit moves the text. |
| Send edits and use OT | Keeps messages small while adjusting conflicting positions. |

For the object store used here, changing a line means writing an updated object, not editing bytes in place. Keep that expensive work out of the live editing path.

## 7. OT on the server and client · 23:00–28:55

**OT = Operational Transformation:** adjust an edit to account for another edit that happened first.

Video example, using positions starting at zero:

```text
Both users start with: Hello!
Alice: insert "," at position 5
Bob:   insert " world" at position 5

Server accepts Alice first: Hello,!
Bob's intended position moves from 5 to 6.
Apply Bob's adjusted edit: Hello, world!
```

The OT rules choose a consistent order when users insert at the same position. Without adjustment, this example could become `Hello world,!`.

### Why does the browser need OT too?

Your browser already shows your own typing before the server confirms it. Another person's incoming edit must fit that local text, including your unconfirmed changes.

```text
Start: abc
Alice already typed X locally: Xabc
Bob's server-accepted edit: add Y at position 3

Applying position 3 directly: XabYc   (wrong)
Client adjusts it to 4:       XabcY   (correct)
```

**Server OT** handles changes to the server's document. **Client OT** handles changes around the browser's pending typing. Use a tested library; insert/delete combinations and other edge cases are difficult.

The server decides edit order. Client clocks and network arrival delays cannot provide a reliable shared order.

Alternatives mentioned: **last-write-wins** is simpler but loses changes; **CRDT** is mentioned, not explained in depth. OT is the video's chosen solution.

## 8. Saving edits and opening a document · 28:55–31:50

Use a **complete copy + later edits**:

```mermaid
sequenceDiagram
    participant A as Alice
    participant S as Edit service
    participant D as Edit database
    participant B as Bob
    participant N as New visitor
    participant F as Document loading

    A->>S: Send small edit
    S->>S: Order and adjust edit with OT
    S->>D: Save accepted edit
    D-->>S: Saved
    S-->>A: Confirm save
    S-->>B: Send accepted edit
    N->>F: Open document
    F->>F: Read complete copy and later saved edits
    F-->>N: Combine into current document
```

For example, object storage has version 10 while the database has edits 11–15. A new visitor loads version 10 and applies edits 11–15 in order.

Simple records to remember; these field names are explanatory:

| Data | Useful fields |
| --- | --- |
| Document details | `documentId`, `title`, `savedCopyVersion`, `objectKey` |
| Accepted edit | `documentId`, `version`, `editId`, `userId`, `baseVersion`, `change` |

`version` orders accepted edits; `baseVersion` is what the user had seen. A stable `editId` prevents retries from inserting the same edit twice.

**Interview note:** confirm only after durable saving. Subscribe to live updates while loading and combine by ID/version so edits arriving during opening are not missed.

## 9. Compaction: combine edits into a file · 31:50–34:50

**Compaction** means applying accumulated edits to the old complete copy and saving a newer complete copy.

```mermaid
flowchart LR
    Z["Last user leaves room"] --> Q["Queue compaction job"]
    Q --> W["Worker loads old copy and later edits"]
    W --> S["Save newer complete copy"]
    S --> P["Publish its location and version"]
    P --> R["Remove or archive covered edits"]
```

The video triggers this when the room's connection count reaches zero. A queue is optional, but decouples the work and supports retries. The next visitor can load the newer copy without replaying all those edits.

**Interview note:** build through a fixed version, publish only after the copy is safely saved, and never remove newer edits if someone reconnects during the job. Versioned object keys also prevent a CDN from serving an old copy under a new version.

The presenter suggests **Cassandra** for the write-heavy edit records. It is a candidate, not a requirement. Store edits by document and version for ordered reads.

## 10. Scaling WebSockets and routing · 34:50–38:00

Ordinary document-service requests are easy to distribute across instances. WebSocket services hold room state, so routing matters.

| | Simple meaning | Scaling effect |
| --- | --- | --- |
| HTTP requests are stateless | Each request contains the information needed to handle it. Our API does not need to remember the previous request; saved data is in shared storage. | Any API instance can handle the next request. |
| WebSocket connections are stateful | A connection stays attached to a server, which remembers its open sockets and room members. | We must know which server holds a connection/room before sending live updates. |

Here, “stateless” describes how we build the HTTP service. It does not mean the application has no saved state.

**In the video's design, every user of one document connects to the same WebSocket/edit instance.** Different documents go to different instances.

```mermaid
flowchart LR
    A["Alice: doc-42"] --> R["Route using document ID"]
    B["Bob: doc-42"] --> R
    C["Charlie: doc-99"] --> R
    R -->|doc-42| S1["Server 1: room doc-42"]
    R -->|doc-99| S2["Server 2: room doc-99"]
```

Use **consistent hashing**: map document IDs onto servers so adding/removing a server moves only part of the documents. Reconnect affected users to the replacement server after failure.

This scales **many documents**, not unlimited editors on one document. The per-document editor limit keeps one room manageable.

**Interview note:** hashing chooses placement; failure handling must also ensure only one server can save edits for a document at a time. Recover from the complete copy plus saved edits.

## 11. Final topics and trade-offs · 38:00–end

- **Client batching/rate control:** combine rapid keystrokes into small batches. Avoid a debounce that postpones sending forever while someone keeps typing.
- **Version history:** retain versioned complete copies and/or old edits. Instead of physically deleting compacted edits, mark them no longer needed for loading while retaining them for history.

> Remember: rooms group collaborators; OT fixes conflicting positions; the database saves small edits; object storage and CDN serve complete copies; compaction combines them; document-ID routing spreads rooms across servers.

## 12. What if thousands of users view the same document?

This extends the video's single-room design: **keep one editing server, but spread viewer connections across many servers.**

```mermaid
flowchart TB
    E["Limited active editors"] --> W["One editing server for doc-42"]
    W -->|Save ordered edits| DB[("Edit database")]
    W -->|Publish saved changes| P["Update distribution / pub-sub"]
    P --> G1["Viewer connection server 1"]
    P --> G2["Viewer connection server 2"]
    G1 --> V1["Some viewers"]
    G2 --> V2["Other viewers"]
    CDN["CDN: complete copy at a known version"] -->|Initial content| V1
    CDN -->|Initial content| V2
```

- **Limit editors:** they share the ordered write path and OT processing.
- **Spread readers:** each viewer connection server holds only part of the audience. Add servers as the audience grows.
- **Publish once, distribute widely:** send each saved change to interested connection servers; each forwards it to its own viewers. This is called fan-out.
- **Cache opening content:** load an immutable complete copy from the CDN, then apply later edits. Subscribe/buffer live events while loading so there is no gap.
- **Handle slow viewers:** batch updates or allow slightly delayed viewing. If a buffer fills, require a fresh load rather than holding unlimited messages.

Include document ID and version in updates. Ignore duplicates; fetch missing edits or a newer complete copy when a version is missing. Pub-sub alone is not the source of truth—the saved edits are.

**Important:** a popular document may never become empty. Also create complete copies periodically, not only when the last user leaves. Otherwise new viewers must load an ever-growing list of edits.

## 13. How do we store version history?

Keep three related collections. A **version** identifies an accepted change; a **snapshot** is a complete copy at one selected version. We do not need a complete copy for every version.

```mermaid
erDiagram
    DOCUMENTS ||--o{ EDITS : has
    DOCUMENTS ||--o{ SNAPSHOTS : has

    DOCUMENTS {
        string documentId PK
        string title
        int latestVersion
        int latestSnapshotVersion
    }
    EDITS {
        string documentId PK
        int version PK
        string editId
        string userId
        int baseVersion
        json change
        datetime createdAt
    }
    SNAPSHOTS {
        string documentId PK
        int version PK
        string objectKey
        string checksum
        datetime createdAt
    }
```

The two `PK` fields in edits/snapshots form a combined key: `(documentId, version)`.

| Collection | What it answers |
| --- | --- |
| `documents` | What is the newest saved version, and which complete copy should I start from? |
| `edits` | What changed in each version, and who changed it? `baseVersion` is what that user had seen. |
| `snapshots` | Where is the complete copy for this version? `objectKey` points to a file, such as `docs/doc-42/v20.json`. |

Example:

```text
documents: doc-42, latestVersion=25, latestSnapshotVersion=20
snapshots: complete copies at versions 0, 10, 20
edits:     saved changes for versions 1 through 25

Open latest version: snapshot 20 + edits 21 through 25
Preview version 17:  snapshot 10 + edits 11 through 17
```

Rules to keep it correct:

1. Save the accepted edit and advance `latestVersion` together. Confirm only after saving. Keep `(documentId, editId)` unique so a retry does not create another version.
2. Build a snapshot through a fixed version. Save its object successfully before publishing its record/reference. Keep the latest-snapshot pointer from moving backwards.
3. Compacted edits can leave the fast-loading path, but retain/archive any edits needed to reconstruct the history you promise. A deletion flag alone does not reduce storage.
4. Restoring version 10 when the latest is 25 creates **version 26** with version 10's content. Record a restore change referencing that content and save a version-26 snapshot. Keep old history; tell editors to reload and preserve any pending text that cannot be merged.

To list history, page through saved edits or show selected snapshot versions. An extra `versions` collection is needed only for additional features such as named versions or custom labels.
