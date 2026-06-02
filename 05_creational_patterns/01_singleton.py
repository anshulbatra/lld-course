"""
Singleton Pattern
Ensures a class has only one instance and provides global access to it.

Three implementations:
  1. Classic (not thread-safe — avoid in production)
  2. Thread-safe with double-checked locking
  3. Borg/Monostate (shared state instead of shared identity)
  4. Module-level singleton (most Pythonic)
"""

import threading
from typing import Any


# ─── 1. Classic Singleton ────────────────────────────────────────────────────

class ClassicSingleton:
    _instance: "ClassicSingleton | None" = None

    def __new__(cls) -> "ClassicSingleton":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        # __init__ is called every time — guard with hasattr
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self.value = 0


# ─── 2. Thread-safe Singleton ─────────────────────────────────────────────────

class ThreadSafeSingleton:
    _instance: "ThreadSafeSingleton | None" = None
    _lock: threading.Lock = threading.Lock()

    def __new__(cls) -> "ThreadSafeSingleton":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:  # double-checked locking
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self._data: dict[str, Any] = {}

    def set(self, key: str, value: Any) -> None:
        self._data[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)


# ─── 3. Practical: Logger Singleton ──────────────────────────────────────────

class Logger:
    _instance: "Logger | None" = None
    _lock: threading.Lock = threading.Lock()

    def __new__(cls) -> "Logger":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self._logs: list[str] = []
            self._level: str = "INFO"

    def set_level(self, level: str) -> None:
        self._level = level

    def info(self, message: str) -> None:
        self._log("INFO", message)

    def warning(self, message: str) -> None:
        self._log("WARN", message)

    def error(self, message: str) -> None:
        self._log("ERROR", message)

    def _log(self, level: str, message: str) -> None:
        entry = f"[{level}] {message}"
        self._logs.append(entry)
        print(entry)

    def get_logs(self) -> list[str]:
        return list(self._logs)


# ─── 4. Config Singleton ─────────────────────────────────────────────────────

class AppConfig:
    """Application-wide configuration — only one instance makes sense."""

    _instance: "AppConfig | None" = None

    def __new__(cls) -> "AppConfig":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self._settings: dict[str, Any] = {
                "debug": False,
                "max_connections": 10,
                "timeout_seconds": 30,
            }

    def get(self, key: str, default: Any = None) -> Any:
        return self._settings.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self._settings[key] = value

    def load(self, config: dict) -> None:
        self._settings.update(config)


# ─── 5. Borg / Monostate (alternative to Singleton) ──────────────────────────
# All instances SHARE state but are different objects.
# More testable than Singleton — you can create fresh instances.

class BorgConfig:
    _shared_state: dict[str, Any] = {}

    def __init__(self):
        self.__dict__ = self._shared_state  # all instances share __dict__

    def set(self, key: str, value: Any) -> None:
        self._shared_state[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        return self._shared_state.get(key, default)


# ─── 6. Database Connection Pool (Singleton real-world) ──────────────────────

class ConnectionPool:
    _instance: "ConnectionPool | None" = None
    _lock: threading.Lock = threading.Lock()

    def __new__(cls, max_connections: int = 10) -> "ConnectionPool":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, max_connections: int = 10):
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self._max = max_connections
            self._available: list[str] = [f"conn_{i}" for i in range(max_connections)]
            self._in_use: set[str] = set()
            self._pool_lock = threading.Lock()

    def acquire(self) -> str | None:
        with self._pool_lock:
            if not self._available:
                return None
            conn = self._available.pop()
            self._in_use.add(conn)
            return conn

    def release(self, conn: str) -> None:
        with self._pool_lock:
            if conn in self._in_use:
                self._in_use.remove(conn)
                self._available.append(conn)

    def stats(self) -> dict:
        return {
            "available": len(self._available),
            "in_use": len(self._in_use),
            "max": self._max,
        }


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Classic Singleton ===")
    s1 = ClassicSingleton()
    s2 = ClassicSingleton()
    print(f"s1 is s2: {s1 is s2}")  # True
    s1.value = 42
    print(f"s2.value: {s2.value}")  # 42 — same instance!

    print("\n=== Logger Singleton ===")
    log1 = Logger()
    log2 = Logger()
    log1.info("Application started")
    log2.warning("Low memory")
    print(f"log1 is log2: {log1 is log2}")
    print(f"All logs: {log1.get_logs()}")  # both loggers see same logs

    print("\n=== Config Singleton ===")
    config1 = AppConfig()
    config1.set("debug", True)
    config2 = AppConfig()
    print(f"config2 debug: {config2.get('debug')}")  # True — same instance

    print("\n=== Borg Pattern ===")
    b1 = BorgConfig()
    b2 = BorgConfig()
    b1.set("theme", "dark")
    print(f"b2 theme: {b2.get('theme')}")  # dark
    print(f"b1 is b2: {b1 is b2}")  # False — different objects, same state

    print("\n=== Connection Pool ===")
    pool = ConnectionPool(max_connections=3)
    c1 = pool.acquire()
    c2 = pool.acquire()
    print(f"Acquired: {c1}, {c2}")
    print(f"Pool stats: {pool.stats()}")
    pool.release(c1)
    print(f"After release: {pool.stats()}")
