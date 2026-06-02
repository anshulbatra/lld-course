"""
Proxy Pattern
Controls access to another object. Same interface as the real subject.

Types:
  Virtual Proxy    — lazy initialization
  Protection Proxy — access control / authorization
  Caching Proxy    — cache expensive operations
  Logging Proxy    — transparent call logging
"""

from abc import ABC, abstractmethod
from functools import wraps
from typing import Optional, Any
import time


# ─── Subject Interface ────────────────────────────────────────────────────────

class Image(ABC):
    @abstractmethod
    def display(self) -> None: ...

    @abstractmethod
    def get_metadata(self) -> dict: ...


# ─── Real Subject ─────────────────────────────────────────────────────────────

class HighResolutionImage(Image):
    def __init__(self, filename: str):
        self.filename = filename
        self._load_image()   # expensive!

    def _load_image(self) -> None:
        print(f"[HiResImage] Loading {self.filename} (expensive disk I/O...)")
        time.sleep(0.1)  # simulate slow load

    def display(self) -> None:
        print(f"[HiResImage] Displaying {self.filename}")

    def get_metadata(self) -> dict:
        return {"filename": self.filename, "resolution": "4K"}


# ─── 1. Virtual Proxy (Lazy Initialization) ───────────────────────────────────

class LazyImageProxy(Image):
    """Does NOT load image until display() is actually called."""

    def __init__(self, filename: str):
        self._filename = filename
        self._real_image: Optional[HighResolutionImage] = None

    def _load_if_needed(self) -> HighResolutionImage:
        if self._real_image is None:
            print(f"[LazyProxy] First access — initializing {self._filename}")
            self._real_image = HighResolutionImage(self._filename)
        return self._real_image

    def display(self) -> None:
        self._load_if_needed().display()

    def get_metadata(self) -> dict:
        # Metadata doesn't require loading the full image
        return {"filename": self._filename, "resolution": "4K (not yet loaded)"}


# ─── 2. Protection Proxy (Access Control) ─────────────────────────────────────

class DatabaseService(ABC):
    @abstractmethod
    def query(self, sql: str) -> list[dict]: ...

    @abstractmethod
    def execute(self, sql: str) -> int: ...


class RealDatabaseService(DatabaseService):
    def query(self, sql: str) -> list[dict]:
        print(f"[DB] Executing query: {sql}")
        return [{"id": 1, "name": "Alice"}]

    def execute(self, sql: str) -> int:
        print(f"[DB] Executing command: {sql}")
        return 1


class ProtectionProxy(DatabaseService):
    """Controls access based on user role."""

    _READ_ROLE = "reader"
    _WRITE_ROLE = "writer"
    _ADMIN_ROLE = "admin"

    def __init__(self, service: DatabaseService, user_role: str):
        self._service = service
        self._role = user_role

    def query(self, sql: str) -> list[dict]:
        if self._role not in (self._READ_ROLE, self._WRITE_ROLE, self._ADMIN_ROLE):
            raise PermissionError(f"Role {self._role!r} cannot execute queries")
        return self._service.query(sql)

    def execute(self, sql: str) -> int:
        if self._role not in (self._WRITE_ROLE, self._ADMIN_ROLE):
            raise PermissionError(f"Role {self._role!r} cannot execute write commands")
        return self._service.execute(sql)


# ─── 3. Caching Proxy ─────────────────────────────────────────────────────────

class WeatherService(ABC):
    @abstractmethod
    def get_weather(self, city: str) -> dict: ...


class RealWeatherService(WeatherService):
    def get_weather(self, city: str) -> dict:
        print(f"[WeatherAPI] Fetching weather for {city} (network call)...")
        time.sleep(0.1)  # simulate network delay
        return {"city": city, "temp": 22, "condition": "sunny"}


class CachingWeatherProxy(WeatherService):
    def __init__(self, service: WeatherService, ttl_seconds: int = 300):
        self._service = service
        self._ttl = ttl_seconds
        self._cache: dict[str, tuple[dict, float]] = {}

    def get_weather(self, city: str) -> dict:
        now = time.time()
        if city in self._cache:
            data, cached_at = self._cache[city]
            if now - cached_at < self._ttl:
                print(f"[Cache] HIT for {city}")
                return data
            print(f"[Cache] EXPIRED for {city}")
        else:
            print(f"[Cache] MISS for {city}")

        data = self._service.get_weather(city)
        self._cache[city] = (data, now)
        return data


# ─── 4. Logging Proxy ─────────────────────────────────────────────────────────

class UserRepository(ABC):
    @abstractmethod
    def find_by_id(self, user_id: int) -> Optional[dict]: ...

    @abstractmethod
    def save(self, user: dict) -> dict: ...

    @abstractmethod
    def delete(self, user_id: int) -> bool: ...


class ConcreteUserRepository(UserRepository):
    def __init__(self):
        self._store: dict[int, dict] = {
            1: {"id": 1, "name": "Alice"},
            2: {"id": 2, "name": "Bob"},
        }

    def find_by_id(self, user_id: int) -> Optional[dict]:
        return self._store.get(user_id)

    def save(self, user: dict) -> dict:
        user_id = user.get("id", max(self._store.keys(), default=0) + 1)
        user["id"] = user_id
        self._store[user_id] = user
        return user

    def delete(self, user_id: int) -> bool:
        return self._store.pop(user_id, None) is not None


class LoggingRepositoryProxy(UserRepository):
    """Transparent logging wrapper — doesn't change behavior."""

    def __init__(self, repository: UserRepository):
        self._repo = repository
        self._call_log: list[str] = []

    def find_by_id(self, user_id: int) -> Optional[dict]:
        start = time.time()
        result = self._repo.find_by_id(user_id)
        elapsed_ms = (time.time() - start) * 1000
        entry = f"find_by_id({user_id}) → {'found' if result else 'not found'} [{elapsed_ms:.2f}ms]"
        self._call_log.append(entry)
        print(f"[RepoLog] {entry}")
        return result

    def save(self, user: dict) -> dict:
        result = self._repo.save(user)
        entry = f"save(id={result.get('id')}) → saved"
        self._call_log.append(entry)
        print(f"[RepoLog] {entry}")
        return result

    def delete(self, user_id: int) -> bool:
        result = self._repo.delete(user_id)
        entry = f"delete({user_id}) → {'deleted' if result else 'not found'}"
        self._call_log.append(entry)
        print(f"[RepoLog] {entry}")
        return result

    def get_audit_log(self) -> list[str]:
        return list(self._call_log)


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Virtual Proxy (Lazy Loading) ===")
    # Create 5 proxies — no loading happens yet
    images: list[Image] = [LazyImageProxy(f"photo_{i}.jpg") for i in range(3)]
    print(f"Created {len(images)} proxies (no loading yet)")

    # Only loaded when accessed
    print("\nAccessing image 0:")
    images[0].display()
    print("\nAccessing image 0 again (already loaded):")
    images[0].display()
    print("\nMetadata (no load needed):")
    print(images[1].get_metadata())

    print("\n=== Protection Proxy (Access Control) ===")
    real_db = RealDatabaseService()
    reader = ProtectionProxy(real_db, "reader")
    writer = ProtectionProxy(real_db, "writer")
    guest = ProtectionProxy(real_db, "guest")

    reader.query("SELECT * FROM users")
    try:
        reader.execute("DELETE FROM users")
    except PermissionError as e:
        print(f"Access denied: {e}")

    writer.execute("INSERT INTO users VALUES (3, 'Charlie')")

    try:
        guest.query("SELECT * FROM users")
    except PermissionError as e:
        print(f"Access denied: {e}")

    print("\n=== Caching Proxy ===")
    weather = CachingWeatherProxy(RealWeatherService(), ttl_seconds=10)
    print(weather.get_weather("London"))
    print(weather.get_weather("London"))  # cache hit
    print(weather.get_weather("Paris"))   # cache miss

    print("\n=== Logging Proxy ===")
    repo = LoggingRepositoryProxy(ConcreteUserRepository())
    repo.find_by_id(1)
    repo.find_by_id(99)
    repo.save({"name": "Charlie"})
    repo.delete(1)
    print(f"\nAudit log: {repo.get_audit_log()}")
