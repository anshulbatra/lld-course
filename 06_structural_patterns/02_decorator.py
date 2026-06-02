"""
Decorator Pattern
Wrap an object to add new behavior dynamically without altering its class.

Key: Decorator implements the SAME interface as the component it wraps,
so they're fully interchangeable and can be stacked.
"""

from abc import ABC, abstractmethod
from functools import wraps
import time
import json


# ─── Component Interface ──────────────────────────────────────────────────────

class DataSource(ABC):
    @abstractmethod
    def write(self, data: str) -> None: ...

    @abstractmethod
    def read(self) -> str: ...


# ─── Concrete Component ───────────────────────────────────────────────────────

class FileDataSource(DataSource):
    def __init__(self, filename: str):
        self._filename = filename
        self._data = ""

    def write(self, data: str) -> None:
        print(f"[File:{self._filename}] Writing {len(data)} bytes")
        self._data = data

    def read(self) -> str:
        print(f"[File:{self._filename}] Reading")
        return self._data


# ─── Base Decorator ───────────────────────────────────────────────────────────

class DataSourceDecorator(DataSource):
    """Base decorator — wraps a DataSource and delegates by default."""

    def __init__(self, wrapped: DataSource):
        self._wrapped = wrapped

    def write(self, data: str) -> None:
        self._wrapped.write(data)

    def read(self) -> str:
        return self._wrapped.read()


# ─── Concrete Decorators ──────────────────────────────────────────────────────

class EncryptionDecorator(DataSourceDecorator):
    def write(self, data: str) -> None:
        encrypted = self._encrypt(data)
        print(f"[Encrypt] Encrypting data")
        super().write(encrypted)

    def read(self) -> str:
        data = super().read()
        print(f"[Encrypt] Decrypting data")
        return self._decrypt(data)

    def _encrypt(self, data: str) -> str:
        return "ENC:" + data[::-1]  # simplified — reverse as "encryption"

    def _decrypt(self, data: str) -> str:
        if data.startswith("ENC:"):
            return data[4:][::-1]
        return data


class CompressionDecorator(DataSourceDecorator):
    def write(self, data: str) -> None:
        compressed = self._compress(data)
        print(f"[Compress] {len(data)} → {len(compressed)} bytes")
        super().write(compressed)

    def read(self) -> str:
        data = super().read()
        print(f"[Compress] Decompressing")
        return self._decompress(data)

    def _compress(self, data: str) -> str:
        return "ZIP:" + data[::2]  # simplified

    def _decompress(self, data: str) -> str:
        if data.startswith("ZIP:"):
            return data[4:]
        return data


class LoggingDecorator(DataSourceDecorator):
    def write(self, data: str) -> None:
        print(f"[Log] write() called with {len(data)} bytes")
        super().write(data)
        print(f"[Log] write() completed")

    def read(self) -> str:
        print(f"[Log] read() called")
        result = super().read()
        print(f"[Log] read() returned {len(result)} bytes")
        return result


# ─── HTTP Handler Decorator (real-world: middleware pattern) ──────────────────

class HttpHandler(ABC):
    @abstractmethod
    def handle(self, request: dict) -> dict: ...


class ConcreteHandler(HttpHandler):
    def handle(self, request: dict) -> dict:
        return {"status": 200, "body": f"Handled: {request.get('path', '/')}"}


class AuthMiddleware(HttpHandler):
    def __init__(self, handler: HttpHandler, required_token: str):
        self._handler = handler
        self._token = required_token

    def handle(self, request: dict) -> dict:
        token = request.get("headers", {}).get("Authorization", "")
        if token != f"Bearer {self._token}":
            return {"status": 401, "body": "Unauthorized"}
        return self._handler.handle(request)


class LoggingMiddleware(HttpHandler):
    def __init__(self, handler: HttpHandler):
        self._handler = handler

    def handle(self, request: dict) -> dict:
        print(f"[Log] {request.get('method', 'GET')} {request.get('path', '/')}")
        start = time.time()
        response = self._handler.handle(request)
        elapsed = (time.time() - start) * 1000
        print(f"[Log] Response {response['status']} in {elapsed:.2f}ms")
        return response


class RateLimitMiddleware(HttpHandler):
    def __init__(self, handler: HttpHandler, max_per_second: int = 10):
        self._handler = handler
        self._max = max_per_second
        self._count = 0

    def handle(self, request: dict) -> dict:
        self._count += 1
        if self._count > self._max:
            return {"status": 429, "body": "Too Many Requests"}
        return self._handler.handle(request)


# ─── Python function decorators (pattern in idiomatic Python) ─────────────────

def logged(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"[Log] Calling {func.__name__}")
        result = func(*args, **kwargs)
        print(f"[Log] {func.__name__} returned {result!r}")
        return result
    return wrapper


def cached(func):
    cache = {}
    @wraps(func)
    def wrapper(*args):
        if args not in cache:
            cache[args] = func(*args)
        return cache[args]
    return wrapper


def retry(max_attempts: int = 3):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    print(f"Attempt {attempt}/{max_attempts} failed: {e}")
                    if attempt == max_attempts:
                        raise
        return wrapper
    return decorator


@logged
@cached
def fibonacci(n: int) -> int:
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Data Source Decorator Stack ===")
    # Stack: Log → Encrypt → Compress → File
    source: DataSource = FileDataSource("data.bin")
    source = CompressionDecorator(source)
    source = EncryptionDecorator(source)
    source = LoggingDecorator(source)

    source.write("Hello, World!")
    print()
    data = source.read()
    print(f"Final data: {data!r}")

    print("\n=== HTTP Middleware Stack ===")
    # Stack: RateLimit → Log → Auth → Handler
    handler: HttpHandler = ConcreteHandler()
    handler = AuthMiddleware(handler, required_token="secret123")
    handler = LoggingMiddleware(handler)
    handler = RateLimitMiddleware(handler, max_per_second=2)

    # Valid request
    resp = handler.handle({
        "method": "GET",
        "path": "/api/data",
        "headers": {"Authorization": "Bearer secret123"},
    })
    print(f"Response: {resp}")

    # Unauthorized
    resp = handler.handle({"method": "GET", "path": "/api/data", "headers": {}})
    print(f"Response: {resp}")

    # Rate limited
    resp = handler.handle({"method": "GET", "path": "/api/data"})
    print(f"Response: {resp}")

    print("\n=== Function Decorator ===")
    print(fibonacci(10))
