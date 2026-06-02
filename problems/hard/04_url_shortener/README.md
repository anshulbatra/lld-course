# LLD Problem: URL Shortener (TinyURL/Bitly)

**Difficulty:** Hard  
**Patterns used:** Singleton, Strategy, Proxy (caching), Observer

---

## Problem Statement

Design a URL shortener system that:
1. Converts long URLs to short codes (e.g., tinyurl.com/abc123)
2. Redirects short URLs to originals
3. Supports custom aliases
4. Handles expiring URLs
5. Tracks analytics (click count, referrer, timestamp)
6. Rate limits users
7. Handles high read traffic with caching

---

## Design Decisions

1. **Short code generation:** 
   - Base62 encoding (a-z, A-Z, 0-9) = 62 chars
   - 6 characters = 62^6 = ~56 billion combinations
   - Random pick + collision check
   - Alternative: MD5 hash of URL, take first 6 chars

2. **Storage:** URL mapping table + analytics table

3. **Caching:** In-memory LRU cache on hot paths (reads >> writes)

4. **Rate limiting:** Token bucket per user

---

## Class Diagram

```
URLShortenerService (Facade, Singleton)
│ + shorten(long_url, user, alias?, ttl?)
│ + resolve(short_code) → long_url
│ + analytics(short_code) → URLStats
│ + delete(short_code, user)

URLMapping
│ - short_code, long_url, user_id
│ - created_at, expires_at
│ - click_count

LRUCache<K, V>
│ - capacity
│ - cache: OrderedDict
│ + get(key), put(key, value)

CodeGenerator (Strategy)
├── RandomBase62Generator
└── HashBasedGenerator

RateLimiter
│ - TokenBucket per user
│ + allow(user_id) → bool

URLStats
│ - total_clicks
│ - clicks_by_day
│ - top_referrers
```

---

## Solution

See `solution.py`
