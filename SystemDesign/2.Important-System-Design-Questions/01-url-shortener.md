# URL Shortener (Bitly) ★★★★★

Turn a long URL such as `https://example.com/products/123...` into a short URL such as `sho.rt/aZ91kP`.

## 1. Requirements

| Type | Requirement |
| --- | --- |
| Functional | Create a short URL from a long URL. Redirect a short URL to its destination. |
| Optional | Expiry date and click analytics. |
| Important | Short codes must be unique. Redirects must be very fast. |

This is a **read-heavy** system: creating a link is occasional, but one popular link can be opened millions of times.

## 2. Data model

One main record is enough at first:

```text
Url
├── code: "aZ91kP"          # unique, indexed / primary key
├── long_url: "https://..."
├── expires_at: optional date
├── user_id: optional
└── created_at
```

`code` is the primary key (or has a unique index). This is the final protection against duplicate short URLs.

## 3. APIs

```http
POST /api/urls
{
  "longUrl": "https://example.com/very/long/path",
  "expiresAt": "2026-12-31"         // optional
}

Response: { "shortUrl": "https://sho.rt/aZ91kP" }

GET /aZ91kP
Response: HTTP 302 + Location: https://example.com/very/long/path
```

## 4. High-level design

![High-level URL shortener architecture](assets/url-shortener-high-level.png)

### Create flow

1. API generates a unique code.
2. Save `code → long_url` in the database.
3. Return the short URL.

### Redirect flow

1. Check Redis first.
2. On a cache miss, read the database.
3. Put the mapping in Redis and redirect the browser.

The API servers are **stateless**: any server can handle any request. This makes adding more servers easy.

## 5. Generate the short code

The code uses **Base62**: `a-z`, `A-Z`, and `0-9`. That gives 62 characters per position.

`62^6` gives about 56 billion possible six-character codes. Seven characters give much more room.

### Option A — Counter + Base62 (best first answer)

```text
Next numeric ID: 125
Base62(125): cb
Stored mapping: cb → https://example.com/...
```

Use a database sequence/counter initially. It is simple and guarantees uniqueness. At very high creation traffic, use a dedicated ID service or give each server a range of IDs.

### Option B — Snowflake ID + Base62 (very large distributed system)

A Snowflake-style ID combines:

```text
timestamp + machine/worker ID + sequence number
```

Each server can create IDs without asking one central counter every time. Convert that number to Base62 before exposing it as a URL code.

### Option C — Hash the long URL

```text
hash(long URL) → take first few characters → code
```

This can produce the same code for the same input, but two different URLs can still collide after truncation. On collision, try a longer/different value and check the database.

**Important:** hashing is not encryption. A hash is one-way; there is no “decryption server.”

| Approach | Use it when | Interview note |
| --- | --- | --- |
| Counter + Base62 | Starting design | Best simple choice |
| Snowflake + Base62 | Very high distributed writes | Avoids one central counter bottleneck |
| Hash | Deduplication is useful | Must handle collisions |

Do not start with ZooKeeper for this problem. It can help coordinate workers in an advanced distributed ID system, but a database sequence is enough for the first version.

## 6. Low-level flows

![Create and redirect flows](assets/url-shortener-low-level-v2.svg)

For an interview, explain the **create flow** first, then the **redirect flow**. The cache-hit redirect is the usual fast path. The database is used only when Redis does not have the mapping.

## 7. Fast redirect path

```text
GET /aZ91kP
    ↓
1. Redis has code? ── yes → check expiry → HTTP 302 to long URL
    ↓ no
2. Read database by code
3. Missing/expired? → 404 or “link expired”
4. Save mapping in Redis with a TTL
5. Return HTTP 302 to the browser
```

Use **302** when analytics or destination changes matter: each click still reaches your service. A **301** can be cached by browsers, so it may reduce traffic to you but makes click tracking and later changes harder.

## 8. Optional features

- **Expiry:** reject expired links during redirect. A scheduled job can later remove expired rows and cache entries to save space.
- **Analytics:** do not make the redirect wait for analytics. Publish a click event to a queue/Kafka, and a separate worker stores daily counts.

## 9. Scaling only when needed

```text
Browser → Load balancer → many stateless URL API servers
                               ├── Redis (hot links)
                               └── URL database
                                      ├── read replicas for heavy reads
                                      └── shards by code when one DB is too large
```

- Redis handles popular links quickly and reduces database reads.
- Read replicas help when database reads become the bottleneck.
- Shard by `code` only after one database cannot hold or serve the data.
- Rate-limit link creation to prevent abuse.
- Validate that destination URLs use allowed protocols such as `http` or `https`.

## 10. A good interview answer

> I would store one `code → long_url` mapping in a database, use a database counter converted to Base62 for unique short codes, and put frequently opened mappings in Redis. Redirect is the hot path, so it checks Redis first and returns a 302. Expiry is checked on reads and cleaned by a scheduled job, while analytics is asynchronous. When traffic grows, I add stateless API servers behind a load balancer, then replicas and sharding only if needed.

## Quick check

**How is uniqueness guaranteed?**  
The code generator should produce unique values, and the database unique key is the final safety net.

**Why use Redis?**  
Most redirects ask for a small set of popular links. Redis serves those mappings much faster than repeatedly reading the database.
