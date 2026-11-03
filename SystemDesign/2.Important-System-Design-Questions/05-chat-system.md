# 05 — Design a Chat System

Build chat for users who already exist in one company. Focus on how conversations, messages, files, and live delivery work.

## 1. Scope

### Functional requirements

| Feature | What it does |
| --- | --- |
| Direct chat | Two users send messages to each other. |
| Group chat | Create/rename groups, add/remove members, assign admins, and leave. |
| Live delivery | Connected users receive new messages immediately. |
| Message states | Show sending, sent, delivered, and seen. |
| History | Read recent messages and load older pages from the database. |
| Attachments | Send images, audio, video, and documents. |
| Delete | A sender can replace their message with “This message was deleted.” |
| Safe retries | Retrying a send does not create a duplicate. |

Assumptions:

- The system already knows the current `userId`. User creation and authentication are outside this design.
- Each user has **one active connection**. Multiple devices and session management are outside scope.
- All saved data, including attachment bytes and pending delivery work, lives in the database.
- Clients hold the visible screen in memory. There is no local message database or offline send queue.
- A disconnected recipient reads database history when they return.
- No directory, presence/last-seen, typing, notifications, mute, reactions, replies, or message editing.

### Quality requirements

- Deliver messages quickly to connected users.
- Save before acknowledging a message as sent.
- Preserve message order within each conversation.
- Scale API servers, WebSocket gateways, and workers horizontally.
- Limit history page size, upload size, and per-connection buffers.
- Check conversation membership for reads, writes, and file downloads.

## 2. The basic idea

Alice sends “Hello” to Bob:

1. Alice's app makes an HTTP send request.
2. The chat service saves the message in the database.
3. Alice receives a response showing `sent`.
4. A worker sends the saved message to Bob through his WebSocket connection.
5. Bob's app acknowledges receipt: `delivered`.
6. Bob opens the conversation and marks it read: `seen`.

**HTTP handles saved actions and reads. WebSocket carries live updates. The database is the source of truth.**

| Term | Meaning |
| --- | --- |
| Conversation | One direct chat or one group. |
| Sequence | A message's position inside a conversation: 1, 2, 3… |
| Gateway | A server holding many open WebSocket connections. |
| Worker | A background process performing delivery or file processing. |
| Outbox | Database records describing committed changes that need live delivery. |
| Transaction | Database changes that either all save together or all roll back. |

## 3. High-level architecture

```mermaid
flowchart TB
    A["Alice's app"] -->|HTTP requests| LB["Load balancer"]
    B["Bob's app"] -->|HTTP requests| LB
    LB --> API["Chat API servers"]
    API -->|Read / transaction| DB[("Database collections")]

    A <-->|WebSocket| GW["WebSocket gateways"]
    B <-->|WebSocket| GW
    GW -->|Register / refresh connection| DB

    DB -->|Claim pending outbox records| W["Delivery workers"]
    W -->|Route live events| GW

    A -->|Upload / download bytes| FILE["Attachment API"]
    B -->|Upload / download bytes| FILE
    FILE -->|Metadata and file chunks| DB
    DB -->|Claim pending scans| SCAN["File processing workers"]
    SCAN -->|Ready / rejected| DB
```

| Component | Responsibility |
| --- | --- |
| Load balancer | Distribute HTTP requests and new WebSocket connections across instances. |
| Chat API | Create conversations, check membership, save/read/delete messages, and update receipts. |
| WebSocket gateways | Maintain active connections and send live events to clients. |
| Database | Store conversation data, messages, files, receipts, and delivery work. |
| Delivery workers | Read committed events and deliver them through the correct gateway. |
| Attachment API/workers | Stream file bytes into the database and validate/process them. |

The diagram separates responsibilities. API and gateway handlers can initially run in the same backend application; workers can run as separate processes. Add more instances as needed.

There is no separate durable broker or object store in this design. Database outbox records provide recoverable delivery work, and database chunks hold file bytes.

## 4. Collections and relationships

“Collection” means a logical set of records. These can be document collections or relational tables. Choose a database with transactions and uniqueness constraints; the write flow below depends on those guarantees.

### 4.1 Collection definitions

```text
users                                      # already exists
  userId, name

conversations                              # one record per chat
  conversationId
  type: direct | group
  title                                    # groups only
  createdBy
  directPairKey                            # sorted user IDs for direct chats
  latestSequence
  createdAt

memberships                                # one record per membership period
  membershipId, conversationId, userId
  role: member | admin
  joinedSequence
  leftSequence                             # null means currently a member

messages                                   # one record per message
  messageId, conversationId, sequence
  senderId, clientMessageId
  type: text | image | audio | video | document | system
  text                                     # text/system messages
  attachmentId                             # attachment messages
  createdAt, deletedAt

message_deliveries                         # received by this user
  conversationId, messageId, recipientId, deliveredAt

read_states                                # highest position marked read
  conversationId, userId, lastReadSequence

attachments                                # metadata, not file bytes
  attachmentId, uploadedBy
  filename, contentType, sizeBytes, checksum
  status: uploading | processing | ready | rejected
  createdAt

attachment_chunks                          # actual database-stored bytes
  attachmentId
  variant: original | thumbnail
  chunkNumber, bytes

active_connections                         # internal delivery routing
  userId, connectionId, gatewayId, expiresAt

outbox                                     # committed changes to deliver
  eventId, conversationId
  type, entityId
  status, leaseUntil, nextAttemptAt

delivery_jobs                              # independently retry each gateway
  eventId, gatewayId
  status, leaseUntil, nextAttemptAt
```

Store IDs in outbox records and read current message state before sending it. This avoids replaying old message text after it has been deleted.

Membership periods preserve who belonged to a group at each sequence. For example, a user joined at 10 and left at 50: they were eligible for messages from 10 through 49. Rejoining creates a new period. For this design, current access requires active membership, and history is limited to the user's membership periods.

### 4.2 Relationship diagram

```mermaid
erDiagram
    USERS ||--o{ MEMBERSHIPS : joins
    CONVERSATIONS ||--o{ MEMBERSHIPS : contains
    CONVERSATIONS ||--o{ MESSAGES : contains
    USERS ||--o{ MESSAGES : sends
    MESSAGES ||--o{ MESSAGE_DELIVERIES : received_by
    USERS ||--o{ READ_STATES : reads
    CONVERSATIONS ||--o{ READ_STATES : tracks
    MESSAGES o|--o| ATTACHMENTS : references
    ATTACHMENTS ||--o{ ATTACHMENT_CHUNKS : stores
    USERS ||--o| ACTIVE_CONNECTIONS : connects
    CONVERSATIONS ||--o{ OUTBOX : produces
    OUTBOX ||--o{ DELIVERY_JOBS : routes
```

For simplicity, one upload can be linked to at most one message. A message can contain text or one attachment.

### 4.3 Indexes and uniqueness

| Collection | Index / rule | Why |
| --- | --- | --- |
| `conversations` | Unique non-null `directPairKey` | One direct conversation per user pair. |
| `memberships` | `(userId, conversationId)`; one active membership per pair | Find a user's chats and check access. |
| `messages` | Unique `(conversationId, sequence)` | One ordered position per message. |
| `messages` | Unique `(conversationId, senderId, clientMessageId)` | Deduplicate send retries. |
| `messages` | `(conversationId, sequence DESC)` | Load recent/older history efficiently. |
| `messages` | Unique non-null `attachmentId` | Link an upload to at most one message. |
| `message_deliveries` | Unique `(conversationId, messageId, recipientId)` | Repeated acknowledgements are safe. |
| `read_states` | Unique `(conversationId, userId)` | One read position per user/chat. |
| `attachment_chunks` | Unique `(attachmentId, variant, chunkNumber)` | Read file parts in order. |
| `active_connections` | Unique `userId` | One active connection per user. |
| `outbox`, `delivery_jobs` | Pending status + next-attempt time | Workers find ready work efficiently. |
| `delivery_jobs` | Unique `(eventId, gatewayId)` | Avoid duplicate routing tasks. |

## 5. APIs and WebSocket events

Assume the current user is already known. Do not accept an arbitrary sender ID as the current user's identity.

### 5.1 Conversations and groups

| API | Purpose |
| --- | --- |
| `POST /conversations` | Create a direct chat or group. |
| `GET /conversations?cursor=...&limit=50` | List the current user's chats with last-message and unread information. |
| `GET /conversations/{id}` | Fetch chat metadata. |
| `PATCH /conversations/{id}` | Rename a group; group admin only. |
| `GET /conversations/{id}/members?cursor=...` | Read a paginated member list. |
| `POST /conversations/{id}/members` | Add existing users; group admin only. |
| `DELETE /conversations/{id}/members/{userId}` | Remove a member or leave the group. |
| `PATCH /conversations/{id}/members/{userId}` | Promote/demote a group admin. |

Example direct chat:

```json
{ "type": "direct", "memberIds": ["bob"] }
```

Example group:

```json
{ "type": "group", "title": "Backend team", "memberIds": ["bob", "charlie"] }
```

The server adds the creator automatically. Direct chats use a sorted pair key such as `alice:bob`, so reopening returns the existing conversation. Use an idempotency key for group creation so a retry does not create a second group.

### 5.2 Messages and receipts

| API | Purpose |
| --- | --- |
| `POST /conversations/{id}/messages` | Save a text or attachment message. |
| `GET /conversations/{id}/messages?beforeSequence=900&limit=50` | Fetch recent messages or an older page. Omit `beforeSequence` for the latest page. |
| `GET /conversations/{id}/messages/{messageId}` | Read one message's current content/deletion marker. |
| `DELETE /conversations/{id}/messages/{messageId}` | Replace the sender's message with a deletion marker. |
| `POST /conversations/{id}/receipts/delivered` | Acknowledge specific received message IDs. |
| `PUT /conversations/{id}/receipts/seen` | Mark read through a sequence. |
| `GET /conversations/{id}/messages/{messageId}/receipts?cursor=...` | Fetch delivered/seen counts and paginated group receipt details. |

Send request:

```json
{
  "clientMessageId": "request-abc-123",
  "type": "text",
  "text": "Hello"
}
```

Response, only after the transaction commits:

```json
{
  "messageId": "m_91",
  "conversationId": "c_42",
  "sequence": 901,
  "status": "sent"
}
```

Delivered body: `{ "messageIds": ["m_91", "m_92"] }`.

Seen body: `{ "upToSequence": 902 }`.

### 5.3 Attachments

| API | Purpose |
| --- | --- |
| `POST /attachments` | Stream a size-limited file upload into database chunks; return its ID. |
| `GET /attachments/{id}` | Read metadata and processing status. |
| `GET /attachments/{id}/content` | Check access and stream file chunks from the database. |
| `GET /attachments/{id}/thumbnail` | Read a generated image/video preview, if available. |
| `DELETE /attachments/{id}` | Delete the current user's unused upload. |

### 5.4 WebSocket

Open one connection using `GET /realtime` with a WebSocket upgrade.

| Direction | Event | Purpose |
| --- | --- | --- |
| Client → server | `ping` | Keep the connection record alive. |
| Server → client | `pong` | Confirm liveness. |
| Server → client | `message_created` | Show a saved message. |
| Server → client | `message_deleted` | Show a deletion marker. |
| Server → client | `receipt_updated` | Update delivered/seen indicators. |
| Server → client | `conversation_updated` | Refresh a group name or chat-list entry. |
| Server → client | `membership_updated` | Refresh group membership or remove access. |
| Server → client | `attachment_updated` | Show processing completion/failure. |

For simplicity, delivery/seen acknowledgements use the HTTP APIs above. They do not need a second WebSocket command implementation.

Example server event:

```json
{
  "eventId": "e_123",
  "type": "message_created",
  "conversationId": "c_42",
  "payload": {
    "messageId": "m_91",
    "sequence": 901,
    "senderId": "alice",
    "type": "text",
    "text": "Hello"
  }
}
```

## 6. Low-level flow: send and deliver a message

```mermaid
sequenceDiagram
    participant A as Alice
    participant API as Chat API
    participant DB as Database
    participant W as Delivery worker
    participant G as Bob's gateway
    participant B as Bob

    A->>API: POST message with clientMessageId
    API->>DB: Begin transaction, lock conversation
    API->>DB: Check membership and duplicate request
    API->>DB: Allocate sequence, insert message + outbox
    DB-->>API: Commit successful
    API-->>A: Sent, messageId, sequence

    W->>DB: Claim outbox event and resolve connections
    DB-->>W: Bob is connected to gateway G
    W->>DB: Save gateway delivery job
    W->>G: Deliver current message state
    G-->>B: WebSocket message_created

    B->>API: POST delivered receipt
    API->>DB: Save receipt + outbox event
    API-->>B: Receipt saved
    Note over W,A: Same worker-to-gateway path updates Alice
```

### What happens inside the transaction?

1. Lock/update the conversation record so concurrent sends cannot choose the same sequence.
2. Check that the sender is still a member.
3. Look for the same `conversationId + senderId + clientMessageId`. Return its existing result on a retry; reject different content under the same ID.
4. Increment `latestSequence`.
5. Insert the message and its outbox record.
6. Commit, then return `sent`.

A record lock means only one send at a time allocates a sequence inside this conversation. Different conversations can accept messages independently.

### Why the outbox?

Without it, the API could save a message, crash before live delivery, and forget the delivery work. Saving the message and outbox record together means a worker can recover the work after a crash.

Workers claim records for a short time. If a worker dies, its claim expires and another worker retries. Create gateway jobs and complete the routing step atomically; each gateway job can retry separately.

If no recipient is connected, complete the live-routing work without creating an offline delivery queue. On retries, discard stale gateway targets or resolve the user's current connection again.

Messages and events can be delivered more than once. The client merges messages by `messageId` and deduplicates events by `eventId`.

## 7. Low-level flow: sent, delivered, and seen

| State | Trigger |
| --- | --- |
| Sending | The send request is in progress; temporary UI state only. |
| Sent | The database committed the message. |
| Delivered | The recipient app explicitly acknowledged receiving it. |
| Seen | The recipient marked the conversation read through its sequence. |

```mermaid
sequenceDiagram
    participant A as Alice
    participant API as Chat API
    participant DB as Database
    participant B as Bob

    B->>API: POST delivered, messageIds = m_91
    API->>DB: Insert delivery record if absent
    Note over API,A: Receipt event reaches Alice over WebSocket
    API-->>B: OK

    B->>API: PUT seen, upToSequence = 901
    API->>DB: lastReadSequence = max(current, 901)
    Note over API,A: Seen event reaches Alice over WebSocket
    API-->>B: OK
```

A socket write or an HTTP history response is not proof of receipt. The app acknowledges after receiving the data.

**Why delivery uses message IDs:** Bob might receive message 901 without having loaded messages 800–900. Recording “delivered through 901” would incorrectly mark those older messages delivered.

**Why seen uses a sequence:** opening the latest conversation intentionally marks earlier visible history as read. If an older request later sends 899, keep 901. Seen also implies delivered for display.

For group counts, use members eligible at the message's sequence, excluding its sender. Count delivery records and read positions for those members. Paginate details rather than returning every member on every message.

Unread counts come from incoming visible messages after the user's read position. Subtracting sequences alone is inaccurate because own messages and system messages also occupy sequences.

## 8. Low-level flow: history and connection routing

### Reading history

```mermaid
sequenceDiagram
    participant C as Client
    participant G as Gateway
    participant API as Chat API
    participant DB as Database

    C->>G: Open WebSocket
    G->>DB: Register userId, connectionId, gatewayId, expiry
    C->>API: GET latest conversation messages
    API->>DB: Check membership and query indexed messages
    DB-->>API: Latest page
    API-->>C: Messages with IDs and sequences
    Note over C: Merge page and live events by message ID
    C->>API: GET messages before oldest loaded sequence
    API-->>C: Older page
```

Establish the socket before fetching the page. Buffer arriving events in memory until the GET finishes, then merge them. This avoids losing a message arriving during initial loading.

On disconnect, discard the connection record or let it expire. On reconnect, open a new connection and read the current chat list and visible conversation page. There is no historical event replay or persistent client queue.

### How a worker finds Bob

```text
active_connections:
  userId: bob
  connectionId: conn-17
  gatewayId: gateway-3
  expiresAt: ...

Worker → gateway-3 → conn-17 → Bob
```

Heartbeats refresh the expiry. A second connection replaces the previous one. Use connection IDs when refreshing/removing records so an old disconnect cannot erase the replacement. Gateways reject delivery for a stale connection mapping.

This is internal routing, not a user-visible online/offline feature.

## 9. Group behavior at scale

A group message is stored **once**, under its conversation ID.

```mermaid
flowchart LR
    M["One saved group message"] --> W["Delivery worker"]
    W --> G1["Gateway 1"]
    W --> G2["Gateway 2"]
    W --> G3["Gateway 3"]
    G1 --> U1["Connected members"]
    G2 --> U2["Connected members"]
    G3 --> U3["Connected members"]
```

The worker resolves active members and groups connections by gateway. Each gateway receives one routing job and sends to its local recipients. Disconnected members later read the shared database history.

Group rules:

- The creator is an admin; admins add/remove members and rename the group.
- Any member may leave, but the last admin must appoint a replacement first.
- Direct-chat membership cannot change.
- Add/remove operations use the conversation's transaction boundary and create ordered system messages.
- A new member starts with history at their join boundary.
- A removed member loses read/write/download access. Recheck access before sending delayed events.
- Use membership periods to handle leaving/rejoining and historical receipt eligibility.

Cap group size and batch membership/connection lookups so a large group does not monopolize a worker.

## 10. Low-level flow: attachments

```mermaid
sequenceDiagram
    participant C as Sender
    participant API as Attachment API
    participant DB as Database
    participant W as File worker
    participant R as Recipient

    C->>API: POST file as multipart upload
    API->>DB: Create uploading metadata
    loop Bounded chunks
        API->>DB: Save attachment chunk
    end
    API->>DB: Mark processing
    API-->>C: attachmentId
    W->>DB: Read chunks, validate, scan, create preview
    W->>DB: Mark ready or rejected
    C->>API: GET attachment status
    API-->>C: Ready

    Note over C,R: Sender posts a normal message with attachmentId
    R->>API: GET attachment content
    API->>DB: Check membership and non-deleted parent message
    DB-->>API: File chunks
    API-->>R: Stream bytes
```

Attachment message body:

```json
{
  "clientMessageId": "request-file-456",
  "type": "document",
  "attachmentId": "a_55"
}
```

The send transaction accepts only a ready attachment owned by the sender and not already linked elsewhere. Message history contains the attachment ID and metadata, not the file bytes.

Stream bounded chunks so the API does not hold the whole file in memory. Enforce upload limits, verify actual size/type, and clean up abandoned uploads. Store previews in database chunks too. Support HTTP Range reads for audio/video seeking.

Keep file chunks separate from text-message collections and place them on separate database shards when needed. Database-only files increase storage, replication, and backup cost; enforce retention and upload limits.

## 11. Message deletion

Only the sender can delete their message under the chosen company policy. Repeating a delete returns the existing deleted result.

In one transaction:

1. Set `deletedAt`.
2. Clear text and remove the message's attachment reference.
3. Keep `messageId` and `sequence` as a deletion marker.
4. Insert a `message_deleted` outbox record.

The worker sends the event to connected members. Clients preserve deletion markers even if a delayed creation event arrives afterwards. Before delivery, workers fetch current state instead of blindly replaying the original text.

Downloads check the live parent message, so deletion removes future file access. Delete unreferenced file chunks asynchronously according to retention rules. Already-viewed content cannot be recalled.

## 12. Scaling and failure handling

| Part | How it scales |
| --- | --- |
| API servers | Add instances behind the load balancer. |
| WebSocket gateways | Add instances; each owns part of the active connections. |
| Workers | Claim separate batches using database leases; retry expired work. |
| Message storage | Partition by `conversationId`; keep a conversation's ordered writes together. |
| History reads | Use indexed cursor queries and bounded pages. |
| Group delivery | Batch recipients by gateway; store the message once. |
| Attachments | Separate chunk storage from hot message queries and stream bytes. |

Keep conversation records, memberships, messages, and their transactional outbox work on a compatible database partition/transaction boundary. A sharded design must preserve the atomic write used above. Attachment bytes can be elsewhere; binding attachment metadata to a message needs transactional coordination if it crosses partitions.

One busy conversation still has an ordered write bottleneck. Use dedicated capacity and group/rate limits before introducing multiple writers.

| Failure | Result |
| --- | --- |
| API crashes before commit | Nothing is acknowledged; retry the same client message ID. |
| API crashes after commit, before response | Retry returns the existing message. |
| Worker crashes | Lease expires and another worker retries. |
| One gateway job fails | Retry that job without repeating completed gateway work unnecessarily. |
| Recipient disconnects | No receipt; message remains in database history. |
| Gateway crashes | Users reconnect elsewhere and read current database state. |
| Slow client | Bound its send buffer; disconnect and reload current state if necessary. |
| Database unavailable | Fail the send; never show an uncommitted message as sent. |

Use replicated database storage with durability appropriate to the failure boundary. Asynchronous replicas can lag; use consistent reads when recent writes must be visible.

Monitor send latency, online delivery latency, outbox age, failed jobs, socket buffers, database contention, and attachment growth.

## 13. What to draw and explain in an interview

Draw the high-level architecture first. Then draw the send sequence and collection relationships.

Walk through Alice sending one text message:

1. Save one message plus its outbox event in a transaction.
2. Return `sent` after commit.
3. Resolve Bob's gateway and deliver through WebSocket.
4. Receive explicit delivered/seen acknowledgements.
5. Explain how IDs prevent duplicates and sequences preserve order.
6. Extend the same path to a group.
7. Put file bytes in separate database chunks.
8. Explain retries, deletion markers, partitioning, and bounded fan-out.

The key relationship is:

```text
Conversation → ordered messages → durable outbox → gateway → recipient
                                              recipient ACK → receipt → sender
```
