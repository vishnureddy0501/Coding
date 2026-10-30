# 06 — Design a Social Media Feed ★★★★★

## Requirements

- User creates posts.
- User sees posts from followed accounts.
- Feed paginates smoothly.
- Likes/comments can be eventually consistent.

## Core data

```text
posts(id, author_id, content, created_at)
follows(follower_id, followee_id)
feed_entries(user_id, post_id, created_at)  # optional precomputed feed
```

## Two ways to build a feed

| Fanout on read | Fanout on write |
|---|---|
| On feed request, find followed users then their posts | On new post, copy reference into each follower's feed |
| Simple writes | Fast feed reads |
| Slow for user following many accounts | Expensive for celebrity with millions of followers |

Start with fanout on read for a small product.

```text
GET /feed?cursor=...
→ find followees
→ query recent posts
→ cursor paginate by (created_at, id)
```

## Practical hybrid

For normal users, fanout on write can precompute feed entries. For celebrities, do not copy one post to millions of feeds; merge celebrity posts during feed read.

## Cache

Cache a user’s first feed page briefly. Invalidate/expire when new relevant posts arrive. Do not make cache the only copy of feed data.

## Check yourself

1. Why is offset pagination weak for a changing feed?
2. Why is fanout on write bad for celebrities?
3. What field pair makes a stable cursor?

### Answers

1. New posts shift pages, causing duplicates/missing posts.
2. One post creates millions of write operations.
3. `(created_at, post_id)`.
