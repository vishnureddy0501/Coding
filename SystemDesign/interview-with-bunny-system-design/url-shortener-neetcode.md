# URL Shortener — NeetCode Revision Notes

Source: [Design a URL Shortener (Bitly) — NeetCodeIO](https://www.youtube.com/watch?v=qSJAvd5Mgio). Notes cover the full video; small implementation clarifications are marked **Interview note**.

## 1. What are we building? · 0:00–5:40

Turn a long URL into a short one:

```text
https://example.com/articles/system-design?source=newsletter
                           ↓
https://sho.rt/aB7xP2q
```

Opening the short URL returns an HTTP redirect. Its `Location` header tells the browser which website to open next. Our server does not download and serve the destination website itself.

Interview order: **requirements → APIs/data → high-level design → scaling and trade-offs**. Explain a simple working design first, then improve it.

## 2. Requirements · 5:40–10:45

| Type | Important points |
| --- | --- |
| Core features | Create a short URL; redirect it to the original URL. |
| Optional feature in the video | Count how often each short URL is requested. |
| Quality | Redirect quickly, remain available, save mappings durably, and prevent duplicate short codes. |
| Outside scope | Authentication, custom aliases, and link expiry. |

A short code must identify only one destination. The video also wants an existing long URL to reuse its short URL; if required, check for that existing mapping during creation.

Video scale assumptions: around **100M daily users**, **1B redirect requests/day**, and **1–5B stored links**. That is roughly 10K requests/second in the video's rounded calculation, with higher peaks. These are planning assumptions, not measured Bitly traffic.

The key point: **redirects are much more frequent and more latency-sensitive than creating links.**

## 3. APIs and redirects · 10:45–16:35

| API | Request | Response |
| --- | --- | --- |
| `POST /api/urls/shorten` | `{ "longUrl": "https://example.com/article" }` | `{ "shortUrl": "https://sho.rt/aB7xP2q" }` |
| `GET /{shortCode}` | Code in the URL path | Redirect with the destination in `Location`. |

The video uses an API-style redirect path; a root-level `/{shortCode}` keeps the public URL shorter. Unknown codes return `404`.

### 301 vs 302: why analytics changes the choice

| Choice | Meaning / trade-off |
| --- | --- |
| `301 Moved Permanently` | Browsers may remember the destination and bypass us on later visits. Faster, but those visits cannot be counted by our server. |
| `302 Found` | Temporary redirect; useful when we want requests to keep reaching our service. More server traffic, better visibility. |

**Interview note:** `302` does not universally forbid caching. Set caching headers explicitly when counting server requests:

```http
HTTP/1.1 302 Found
Location: https://example.com/article
Cache-Control: no-store
```

The video demonstrates a tiny implementation using an in-memory map. It works functionally, but a restart loses the mappings and multiple servers do not share that map.

## 4. High-level architecture · 16:35–24:30

```mermaid
flowchart TB
    C["Client browser"] --> G["API gateway / load balancer"]
    G -->|Create short URL| S["Shortening service"]
    G -->|Resolve short code| R["Redirection service"]
    S -->|Save mapping| DB[("URL database")]
    R -->|Look up hot mappings| CACHE[("Redis mapping cache")]
    R -->|Cache miss| DB
    G -.->|Internal redirect event| A["Analytics service"]
    A --> COUNT[("In-memory click counters")]
    COUNT -->|Periodic batch flush| DB
```

| Part | Why it exists |
| --- | --- |
| Shortening service | Generates a unique code and saves its destination. |
| Redirection service | Resolves codes and returns redirects quickly. |
| Database | Stores mappings durably, independently of application instances. |
| Redis mapping cache | Keeps frequently used mappings in memory to reduce database reads. |
| Analytics service/counters | Accumulates counts without updating the database on every redirect. |
| API gateway | Routes requests and can handle shared concerns such as rate limits. |

**These can initially be one application.** The video splits services to explain the pattern, but says this may be unnecessary for such a small API. Do not add microservices just to add boxes.

## 5. Data to store · 24:30–29:30

One main collection/table is enough:

```mermaid
erDiagram
    URLS {
        string shortCode PK
        string longUrl
        string userId
        datetime createdAt
        bigint usedCount
    }
```

| Field | Why store it? |
| --- | --- |
| `shortCode` | Unique lookup key, such as `aB7xP2q`; primary-key index makes reads fast. |
| `longUrl` | The destination returned in the redirect. |
| `userId` | Who created it, if ownership is needed. Login details are outside scope. |
| `createdAt` | When the mapping was created. |
| `usedCount` | Saved analytics total, updated in batches. It can later move to a separate analytics table. |

Store the code rather than repeating the short-domain prefix in every row. Users are an existing entity; there is no need to design their schema here.

The video estimates roughly 1 KB/record, making billions of links a few TB before indexes/replication. Its conclusion: storage capacity alone does not force sharding. Request rate may become the more immediate problem.

## 6. How short should the code be?

Use `a–z`, `A–Z`, and `0–9`: **62 possible characters**, called Base62.

```text
6 characters → 62^6 ≈ 56.8 billion possible codes
7 characters → 62^7 ≈ 3.52 trillion possible codes
```

Each additional character multiplies the space by 62. A large code space reduces collisions, but does not eliminate them.

## 7. Generating unique codes · 29:30–37:40

| Method | How it works | Trade-off |
| --- | --- | --- |
| Counter + Base62 | Allocate a unique number, then encode it using Base62. | No collisions if numbers never repeat; shared counter needs reliable coordination. Codes are predictable. |
| Random Base62 string | Generate 6–8 characters, attempt insertion, retry if taken. | Simple and distributed; collisions require retries. |
| Hash + shorten | Hash the long URL and take a short representation. | The video's chosen direction; truncation can still collide. |

### Counter correctness

Use an atomic allocation such as Redis `INCR`. Do not separately read and then increment: two callers could read the same number. If the counter is lost/reset during failure, IDs could repeat. Use a durable allocator or disjoint number ranges, and keep database uniqueness checks.

### Hash/random correctness

**Interview notes:**

- A hash is deterministic: hashing the same URL again gives the same result. On a true collision with a different destination, add a changing salt/nonce before hashing again.
- A hexadecimal hash uses only 16 characters, not 62. Encode the digest into Base62 before truncating if relying on the Base62 capacity above.
- Enforce uniqueness in the database. “Check then insert” alone is unsafe when two servers create the same code concurrently.
- Retry a bounded number of times, then increase code length or return a retryable error. Never overwrite an existing mapping.

```mermaid
flowchart TD
    A["Receive long URL"] --> E{"Existing mapping to reuse?"}
    E -->|Yes| RETURN["Return existing short URL"]
    E -->|No| GEN["Generate candidate code"]
    GEN --> INSERT["Insert with unique shortCode constraint"]
    INSERT -->|Saved| OK["Return new short URL"]
    INSERT -->|Code collision| RETRY["Change random input and retry within limit"]
    RETRY --> GEN
```

If one-code-per-long-URL is required, also enforce that reuse rule atomically in storage. Otherwise simultaneous creates can produce different codes for the same destination.

## 8. Fast redirects and database scaling · 37:40–43:30

```mermaid
sequenceDiagram
    participant B as Browser
    participant S as Redirect service
    participant C as Redis cache
    participant D as Database
    participant W as Destination website

    B->>S: GET short code
    S->>C: Find long URL
    alt Cache hit
        C-->>S: Long URL
    else Cache miss
        S->>D: Indexed lookup by shortCode
        D-->>S: Long URL or not found
        S->>C: Cache successful lookup
    end
    S-->>B: 302 and Location header, or 404
    B->>W: Follow Location when redirect returned
```

This is **cache-aside**: check cache, read database on a miss, then populate cache.

| Improvement | When it helps |
| --- | --- |
| Index on `shortCode` | Find one mapping without scanning all rows. |
| Redis cache | Popular links get many reads; old links often receive few. Cache the hot subset. |
| Read replicas | Spread database reads; newly created links may need primary fallback while replicas catch up. |
| Bigger database machine | Can increase capacity, but has a ceiling. |
| Sharding | Splits records across databases; adds complexity, so introduce only when needed. |

Add stateless service instances behind the load balancer. Shared database/cache records let any instance handle a request.

**Browser redirect caching and server mapping caching are different:** we can prevent the browser from caching redirects for analytics while still caching `shortCode → longUrl` in Redis.

Latency means time per request; throughput means requests per second. They are different, but database overload can worsen both.

## 9. Analytics without slowing redirects · 43:30–48:33

Count redirect requests, not short-URL creation requests. Do not synchronously update the database count for every click—that recreates a heavy database workload even when reads hit Redis.

```mermaid
flowchart LR
    R["Redirect request"] --> RESPONSE["Resolve and return redirect"]
    R -.->|Internal counting work| A["Analytics service"]
    A --> M[("Redis counters per short code")]
    M -->|Periodic batch| F["Flush worker"]
    F --> D[("Saved counts in database")]
```

- Increment in-memory counters quickly; periodically flush accumulated counts, for example every 60 seconds.
- Analytics is internal work, not a third public client API.
- A scheduled task can run inside a process: the video demonstrates Node.js `setInterval` and mentions cron libraries. It need not be a separate machine.
- The video's basic design accepts losing recent unflushed counts after a failure. The loss window depends on successful flushes; it is not always exactly 60 seconds.
- **Interview note:** swap/drain a batch safely and give it a unique batch ID when persisting. Do not clear increments arriving during a flush or double-count a retried batch.

Counts are eventually updated. They measure requests reaching us, not guaranteed unique people; browser-cached visits are invisible. If lossless analytics is required, add a durable event pipeline rather than promising it from memory-only counters.

## 10. Interview answer to remember

> Save a unique short-code-to-long-URL mapping. On a visit, look up the destination through Redis and return an HTTP redirect. Choose redirect caching based on analytics needs. Enforce code uniqueness in the database, scale reads with caching/replicas, and batch analytics writes so counting does not slow redirects.

Implementation references: [HTTP redirect semantics](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.4), [Redis INCR](https://redis.io/docs/latest/commands/incr/).
