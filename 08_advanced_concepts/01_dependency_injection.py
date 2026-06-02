"""
Dependency Injection — the practical mechanism behind DIP.
"""

from abc import ABC, abstractmethod
from typing import Any, TypeVar, Type
import functools

T = TypeVar("T")


# ─── Interfaces ───────────────────────────────────────────────────────────────

class IDatabase(ABC):
    @abstractmethod
    def save(self, table: str, data: dict) -> str: ...
    @abstractmethod
    def find(self, table: str, id: str) -> dict | None: ...


class IEmailService(ABC):
    @abstractmethod
    def send(self, to: str, subject: str, body: str) -> None: ...


class IHasher(ABC):
    @abstractmethod
    def hash(self, value: str) -> str: ...
    @abstractmethod
    def verify(self, value: str, hashed: str) -> bool: ...


# ─── Concrete Implementations ─────────────────────────────────────────────────

class InMemoryDB(IDatabase):
    def __init__(self):
        self._store: dict[str, dict[str, dict]] = {}
        self._counters: dict[str, int] = {}

    def save(self, table: str, data: dict) -> str:
        self._counters[table] = self._counters.get(table, 0) + 1
        id_ = str(self._counters[table])
        self._store.setdefault(table, {})[id_] = {**data, "id": id_}
        return id_

    def find(self, table: str, id: str) -> dict | None:
        return self._store.get(table, {}).get(id)


class ConsoleEmailService(IEmailService):
    def send(self, to: str, subject: str, body: str) -> None:
        print(f"[Email] To={to} | Subject={subject}")


class MockEmailService(IEmailService):
    def __init__(self):
        self.sent: list[dict] = []

    def send(self, to: str, subject: str, body: str) -> None:
        self.sent.append({"to": to, "subject": subject})


class SimpleHasher(IHasher):
    def hash(self, value: str) -> str:
        return f"hash_{value[::-1]}"  # NOT secure — demo only

    def verify(self, value: str, hashed: str) -> bool:
        return self.hash(value) == hashed


# ─── 1. Constructor Injection ─────────────────────────────────────────────────

class UserService:
    def __init__(self, db: IDatabase, email: IEmailService, hasher: IHasher):
        self._db = db
        self._email = email
        self._hasher = hasher

    def register(self, username: str, password: str, email_addr: str) -> dict:
        hashed = self._hasher.hash(password)
        user_id = self._db.save("users", {
            "username": username,
            "email": email_addr,
            "password_hash": hashed,
        })
        self._email.send(email_addr, "Welcome!", f"Hi {username}, welcome!")
        return {"user_id": user_id, "username": username}

    def login(self, username: str, password: str) -> bool:
        # simplified — real version would search by username
        user = self._db.find("users", "1")
        if not user:
            return False
        return self._hasher.verify(password, user["password_hash"])


# ─── 2. Method Injection ──────────────────────────────────────────────────────

class ReportService:
    def generate(self, data: dict, email_service: IEmailService, recipient: str) -> str:
        """email_service is injected per-call, not per-instance."""
        report = f"Report: {data}"
        email_service.send(recipient, "Your Report", report)
        return report


# ─── 3. Simple DI Container ───────────────────────────────────────────────────

class Container:
    """Minimal IoC container — wires up the dependency graph."""

    def __init__(self):
        self._bindings: dict[type, Any] = {}
        self._singletons: dict[type, Any] = {}

    def bind(self, interface: type, implementation: Any) -> None:
        """Bind interface to implementation (instance or factory)."""
        self._bindings[interface] = implementation

    def singleton(self, interface: type, implementation: Any) -> None:
        """Bind interface to a singleton instance."""
        self._bindings[interface] = implementation
        self._singletons[interface] = None  # mark as singleton

    def resolve(self, interface: type) -> Any:
        if interface in self._singletons:
            if self._singletons[interface] is None:
                impl = self._bindings[interface]
                self._singletons[interface] = impl() if callable(impl) else impl
            return self._singletons[interface]

        impl = self._bindings.get(interface)
        if impl is None:
            raise KeyError(f"No binding for {interface}")
        return impl() if callable(impl) else impl


# ─── 4. Testing with DI ───────────────────────────────────────────────────────

def test_user_registration():
    """Demonstrate how DI enables testing without real infrastructure."""
    db = InMemoryDB()
    email = MockEmailService()
    hasher = SimpleHasher()

    service = UserService(db, email, hasher)
    user = service.register("alice", "password123", "alice@example.com")

    assert user["username"] == "alice"
    assert len(email.sent) == 1
    assert email.sent[0]["to"] == "alice@example.com"
    print("✓ Registration test passed")

    logged_in = service.login("alice", "password123")
    assert logged_in
    print("✓ Login test passed")

    wrong_login = service.login("alice", "wrong_password")
    assert not wrong_login
    print("✓ Wrong password test passed")


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== 1. Constructor Injection ===")
    db = InMemoryDB()
    email_svc = ConsoleEmailService()
    hasher = SimpleHasher()

    user_svc = UserService(db, email_svc, hasher)
    user = user_svc.register("alice", "secret", "alice@example.com")
    print(f"Registered: {user}")

    print("\n=== 2. Method Injection ===")
    report_svc = ReportService()
    mock_email = MockEmailService()
    report = report_svc.generate({"total": 1234}, mock_email, "manager@example.com")
    print(f"Report generated, emails sent: {mock_email.sent}")

    print("\n=== 3. DI Container ===")
    container = Container()
    container.singleton(IDatabase, InMemoryDB)
    container.bind(IEmailService, ConsoleEmailService)
    container.bind(IHasher, SimpleHasher)

    db_instance = container.resolve(IDatabase)
    db_again = container.resolve(IDatabase)
    print(f"Singleton: same instance? {db_instance is db_again}")

    print("\n=== 4. Testing with DI (zero real infrastructure) ===")
    test_user_registration()
