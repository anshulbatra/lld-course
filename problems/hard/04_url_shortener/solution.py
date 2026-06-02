"""
URL Shortener — Complete LLD Solution

Patterns: Singleton (service), Strategy (code generation),
          Proxy/Decorator (caching), Observer (analytics)
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from collections import OrderedDict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum, auto
from typing import Optional
import hashlib
import random
import string
import time


# ─── URL Mapping ──────────────────────────────────────────────────────────────

@dataclass
class URLMapping:
    short_code: str
    long_url: str
    user_id: str
    created_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    click_count: int = 0
    is_custom: bool = False

    def is_expired(self) -> bool:
        return self.expires_at is not None and datetime.now() > self.expires_at

    def record_click(self) -> None:
        self.click_count += 1

    def __repr__(self) -> str:
        status = "EXPIRED" if self.is_expired() else "ACTIVE"
        return f"URLMapping({self.short_code} → {self.long_url[:40]}..., {status}, clicks={self.click_count})"


@dataclass
class ClickRecord:
    short_code: str
    timestamp: datetime
    referrer: str
    ip_address: str
    user_agent: str = ""


@dataclass
class URLStats:
    short_code: str
    long_url: str
    total_clicks: int
    created_at: datetime
    expires_at: Optional[datetime]
    clicks_by_day: dict[str, int]  # date_str → count
    top_referrers: dict[str, int]  # referrer → count

    def __repr__(self) -> str:
        return (
            f"URLStats({self.short_code}, "
            f"clicks={self.total_clicks}, "
            f"top_referrer={max(self.top_referrers, key=self.top_referrers.get, default='none')})"
        )


# ─── LRU Cache ────────────────────────────────────────────────────────────────

class LRUCache:
    def __init__(self, capacity: int):
        self._capacity = capacity
        self._cache: OrderedDict = OrderedDict()
        self._hits = 0
        self._misses = 0

    def get(self, key: str) -> Optional[str]:
        if key not in self._cache:
            self._misses += 1
            return None
        self._cache.move_to_end(key)
        self._hits += 1
        return self._cache[key]

    def put(self, key: str, value: str) -> None:
        if key in self._cache:
            self._cache.move_to_end(key)
        else:
            if len(self._cache) >= self._capacity:
                evicted = self._cache.popitem(last=False)
                print(f"  [Cache] Evicted: {evicted[0]}")
        self._cache[key] = value

    def invalidate(self, key: str) -> None:
        self._cache.pop(key, None)

    def stats(self) -> dict:
        total = self._hits + self._misses
        rate = self._hits / total if total else 0
        return {
            "hits": self._hits,
            "misses": self._misses,
            "hit_rate": f"{rate:.1%}",
            "size": len(self._cache),
        }


# ─── Code Generation Strategies ───────────────────────────────────────────────

class CodeGenerator(ABC):
    CHARS = string.ascii_letters + string.digits  # 62 chars base62

    @abstractmethod
    def generate(self, long_url: str = "") -> str: ...

    def is_valid_code(self, code: str) -> bool:
        return (
            2 <= len(code) <= 15
            and all(c in self.CHARS for c in code)
        )


class RandomBase62Generator(CodeGenerator):
    def __init__(self, length: int = 6):
        self._length = length

    def generate(self, long_url: str = "") -> str:
        return "".join(random.choices(self.CHARS, k=self._length))


class HashBasedGenerator(CodeGenerator):
    def __init__(self, length: int = 6):
        self._length = length

    def generate(self, long_url: str = "") -> str:
        hash_hex = hashlib.md5(long_url.encode()).hexdigest()
        # Convert hex to base62
        num = int(hash_hex[:16], 16)
        code = []
        for _ in range(self._length):
            code.append(self.CHARS[num % 62])
            num //= 62
        return "".join(code)


# ─── Rate Limiter (Token Bucket) ─────────────────────────────────────────────

class TokenBucket:
    def __init__(self, capacity: int, refill_rate: float):
        self._capacity = capacity
        self._tokens = float(capacity)
        self._refill_rate = refill_rate  # tokens per second
        self._last_refill = time.time()

    def consume(self, tokens: int = 1) -> bool:
        self._refill()
        if self._tokens >= tokens:
            self._tokens -= tokens
            return True
        return False

    def _refill(self) -> None:
        now = time.time()
        elapsed = now - self._last_refill
        self._tokens = min(
            self._capacity,
            self._tokens + elapsed * self._refill_rate,
        )
        self._last_refill = now


class RateLimiter:
    def __init__(self, requests_per_minute: int = 30):
        self._rpm = requests_per_minute
        self._buckets: dict[str, TokenBucket] = {}

    def is_allowed(self, user_id: str) -> bool:
        if user_id not in self._buckets:
            self._buckets[user_id] = TokenBucket(
                capacity=self._rpm,
                refill_rate=self._rpm / 60.0,
            )
        return self._buckets[user_id].consume()


# ─── URL Repository (simulates DB) ────────────────────────────────────────────

class URLRepository:
    def __init__(self):
        self._mappings: dict[str, URLMapping] = {}  # short_code → mapping
        self._by_user: dict[str, list[str]] = {}    # user_id → [short_codes]
        self._clicks: list[ClickRecord] = []

    def save(self, mapping: URLMapping) -> None:
        self._mappings[mapping.short_code] = mapping
        self._by_user.setdefault(mapping.user_id, []).append(mapping.short_code)

    def get(self, short_code: str) -> Optional[URLMapping]:
        return self._mappings.get(short_code)

    def exists(self, short_code: str) -> bool:
        return short_code in self._mappings

    def delete(self, short_code: str) -> bool:
        mapping = self._mappings.pop(short_code, None)
        if mapping:
            codes = self._by_user.get(mapping.user_id, [])
            if short_code in codes:
                codes.remove(short_code)
            return True
        return False

    def get_by_user(self, user_id: str) -> list[URLMapping]:
        codes = self._by_user.get(user_id, [])
        return [self._mappings[c] for c in codes if c in self._mappings]

    def record_click(self, click: ClickRecord) -> None:
        self._clicks.append(click)
        mapping = self._mappings.get(click.short_code)
        if mapping:
            mapping.record_click()

    def get_clicks(self, short_code: str) -> list[ClickRecord]:
        return [c for c in self._clicks if c.short_code == short_code]


# ─── URL Shortener Service (Facade + Singleton) ───────────────────────────────

class URLShortenerService:
    _instance: Optional["URLShortenerService"] = None
    BASE_URL = "https://short.ly/"

    def __new__(cls) -> "URLShortenerService":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self._repo = URLRepository()
            self._cache = LRUCache(capacity=1000)
            self._generator: CodeGenerator = RandomBase62Generator(length=6)
            self._rate_limiter = RateLimiter(requests_per_minute=30)

    @classmethod
    def reset(cls) -> None:
        cls._instance = None

    def set_generator(self, generator: CodeGenerator) -> None:
        self._generator = generator

    def shorten(
        self,
        long_url: str,
        user_id: str,
        custom_alias: Optional[str] = None,
        ttl_days: Optional[int] = None,
    ) -> Optional[str]:
        if not self._rate_limiter.is_allowed(user_id):
            print(f"  Rate limit exceeded for user {user_id}")
            return None

        if not self._validate_url(long_url):
            print(f"  Invalid URL: {long_url}")
            return None

        short_code = custom_alias
        if short_code:
            if self._repo.exists(short_code):
                print(f"  Alias '{short_code}' is already taken")
                return None
            if not self._generator.is_valid_code(short_code):
                print(f"  Invalid alias format: {short_code}")
                return None
        else:
            short_code = self._generate_unique_code(long_url)

        expires_at = datetime.now() + timedelta(days=ttl_days) if ttl_days else None

        mapping = URLMapping(
            short_code=short_code,
            long_url=long_url,
            user_id=user_id,
            expires_at=expires_at,
            is_custom=custom_alias is not None,
        )
        self._repo.save(mapping)
        self._cache.put(short_code, long_url)

        short_url = self.BASE_URL + short_code
        print(f"  Shortened: {long_url[:40]}... → {short_url}")
        return short_url

    def resolve(
        self,
        short_code: str,
        referrer: str = "direct",
        ip: str = "0.0.0.0",
    ) -> Optional[str]:
        # Check cache first
        long_url = self._cache.get(short_code)
        if long_url:
            print(f"  [Cache HIT] {short_code}")
        else:
            mapping = self._repo.get(short_code)
            if not mapping:
                print(f"  Short code not found: {short_code}")
                return None
            if mapping.is_expired():
                print(f"  URL has expired: {short_code}")
                return None
            long_url = mapping.long_url
            self._cache.put(short_code, long_url)
            print(f"  [Cache MISS] {short_code}")

        # Record click asynchronously (in real system, this would be async)
        click = ClickRecord(
            short_code=short_code,
            timestamp=datetime.now(),
            referrer=referrer,
            ip_address=ip,
        )
        self._repo.record_click(click)
        return long_url

    def delete(self, short_code: str, user_id: str) -> bool:
        mapping = self._repo.get(short_code)
        if not mapping:
            print(f"  URL not found: {short_code}")
            return False
        if mapping.user_id != user_id:
            print(f"  Permission denied: user {user_id} doesn't own {short_code}")
            return False
        self._repo.delete(short_code)
        self._cache.invalidate(short_code)
        print(f"  Deleted: {short_code}")
        return True

    def analytics(self, short_code: str) -> Optional[URLStats]:
        mapping = self._repo.get(short_code)
        if not mapping:
            return None

        clicks = self._repo.get_clicks(short_code)
        clicks_by_day: dict[str, int] = {}
        referrers: dict[str, int] = {}

        for click in clicks:
            day = click.timestamp.strftime("%Y-%m-%d")
            clicks_by_day[day] = clicks_by_day.get(day, 0) + 1
            referrers[click.referrer] = referrers.get(click.referrer, 0) + 1

        return URLStats(
            short_code=short_code,
            long_url=mapping.long_url,
            total_clicks=mapping.click_count,
            created_at=mapping.created_at,
            expires_at=mapping.expires_at,
            clicks_by_day=clicks_by_day,
            top_referrers=referrers,
        )

    def get_user_urls(self, user_id: str) -> list[dict]:
        mappings = self._repo.get_by_user(user_id)
        return [
            {
                "short_url": self.BASE_URL + m.short_code,
                "long_url": m.long_url[:50],
                "clicks": m.click_count,
                "expires": str(m.expires_at.date()) if m.expires_at else "never",
            }
            for m in mappings
        ]

    def _generate_unique_code(self, long_url: str) -> str:
        for _ in range(10):  # max retries
            code = self._generator.generate(long_url)
            if not self._repo.exists(code):
                return code
        raise RuntimeError("Failed to generate unique short code after 10 attempts")

    def _validate_url(self, url: str) -> bool:
        return url.startswith(("http://", "https://")) and len(url) > 10

    def cache_stats(self) -> dict:
        return self._cache.stats()


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    URLShortenerService.reset()
    service = URLShortenerService()

    print("=== Shorten URLs ===")
    url1 = service.shorten(
        "https://www.example.com/very/long/path/to/article/about-lld-course",
        user_id="user1",
    )
    url2 = service.shorten(
        "https://docs.python.org/3/library/abc.html",
        user_id="user1",
        custom_alias="pyabc",
    )
    url3 = service.shorten(
        "https://github.com/user/repo/blob/main/README.md",
        user_id="user2",
        ttl_days=30,
    )

    # Try duplicate alias
    service.shorten("https://example.com", user_id="user2", custom_alias="pyabc")

    print("\n=== Resolve URLs ===")
    code1 = url1.replace(URLShortenerService.BASE_URL, "") if url1 else None
    if code1:
        for referrer, ip in [
            ("google.com", "1.2.3.4"),
            ("twitter.com", "5.6.7.8"),
            ("direct", "9.10.11.12"),
            ("google.com", "1.1.1.1"),
        ]:
            result = service.resolve(code1, referrer, ip)
            print(f"  Resolved: {result[:50]}...")

    # Resolve again — should hit cache
    service.resolve(code1, "cache_test")

    print("\n=== Analytics ===")
    if code1:
        stats = service.analytics(code1)
        print(f"  {stats}")
        print(f"  Clicks by day: {stats.clicks_by_day}")
        print(f"  Top referrers: {stats.top_referrers}")

    print("\n=== User URLs ===")
    user_urls = service.get_user_urls("user1")
    for url in user_urls:
        print(f"  {url}")

    print("\n=== Cache Stats ===")
    print(service.cache_stats())

    print("\n=== Delete ===")
    service.delete("pyabc", "user1")
    service.delete("pyabc", "user2")  # permission denied

    print("\n=== Strategy: Hash-based generator ===")
    service.set_generator(HashBasedGenerator(length=7))
    url4 = service.shorten(
        "https://example.com/deterministic-url",
        user_id="user1",
    )
    print(f"  Hash-based short: {url4}")
    url4_again = service.shorten(
        "https://example.com/deterministic-url",
        user_id="user1",
    )
    print(f"  Same URL again: {url4_again}")
