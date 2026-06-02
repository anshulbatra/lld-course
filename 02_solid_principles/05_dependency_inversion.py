"""
Dependency Inversion Principle (DIP)
"High-level modules should not depend on low-level modules.
Both should depend on abstractions."

This is the key to testability and flexibility.
Dependency Injection is the mechanism that implements DIP.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


# ─── VIOLATION: High-level depends on low-level ───────────────────────────────

class MySQLDatabase:  # low-level
    def save(self, data: dict) -> None:
        print(f"[MySQL] INSERT {data}")

    def find(self, id: int) -> dict:
        return {"id": id, "name": "Alice"}


class BadOrderService:  # high-level — tightly coupled to MySQL!
    def __init__(self):
        self._db = MySQLDatabase()  # directly instantiated!

    def place_order(self, user_id: int, item: str) -> None:
        order = {"user_id": user_id, "item": item, "status": "placed"}
        self._db.save(order)  # can't swap DB without editing OrderService

    # To test this, you MUST have MySQL running — no way to inject a mock!


# ─── CORRECT: Both depend on abstraction ─────────────────────────────────────

class IDatabase(ABC):
    """Abstraction that both sides depend on."""

    @abstractmethod
    def save(self, collection: str, data: dict) -> str:
        """Returns ID of saved record."""
        ...

    @abstractmethod
    def find_by_id(self, collection: str, record_id: str) -> dict | None: ...

    @abstractmethod
    def find_all(self, collection: str) -> list[dict]: ...

    @abstractmethod
    def delete(self, collection: str, record_id: str) -> bool: ...


class IEmailService(ABC):
    @abstractmethod
    def send(self, to: str, subject: str, body: str) -> None: ...


class ILogger(ABC):
    @abstractmethod
    def info(self, message: str) -> None: ...

    @abstractmethod
    def error(self, message: str) -> None: ...


# Low-level implementations
class InMemoryDatabase(IDatabase):
    """Great for testing — zero infrastructure needed."""

    def __init__(self):
        self._store: dict[str, dict[str, dict]] = {}
        self._counters: dict[str, int] = {}

    def save(self, collection: str, data: dict) -> str:
        self._counters[collection] = self._counters.get(collection, 0) + 1
        record_id = str(self._counters[collection])
        self._store.setdefault(collection, {})[record_id] = {**data, "id": record_id}
        return record_id

    def find_by_id(self, collection: str, record_id: str) -> dict | None:
        return self._store.get(collection, {}).get(record_id)

    def find_all(self, collection: str) -> list[dict]:
        return list(self._store.get(collection, {}).values())

    def delete(self, collection: str, record_id: str) -> bool:
        col = self._store.get(collection, {})
        if record_id in col:
            del col[record_id]
            return True
        return False


class PostgresDatabase(IDatabase):
    """Production implementation."""

    def __init__(self, connection_string: str):
        self._conn = connection_string

    def save(self, collection: str, data: dict) -> str:
        print(f"[Postgres] INSERT INTO {collection}: {data}")
        return "pg_123"

    def find_by_id(self, collection: str, record_id: str) -> dict | None:
        print(f"[Postgres] SELECT FROM {collection} WHERE id={record_id}")
        return {"id": record_id, "simulated": True}

    def find_all(self, collection: str) -> list[dict]:
        print(f"[Postgres] SELECT * FROM {collection}")
        return []

    def delete(self, collection: str, record_id: str) -> bool:
        print(f"[Postgres] DELETE FROM {collection} WHERE id={record_id}")
        return True


class ConsoleLogger(ILogger):
    def info(self, message: str) -> None:
        print(f"[INFO] {message}")

    def error(self, message: str) -> None:
        print(f"[ERROR] {message}")


class SilentLogger(ILogger):
    """For tests — no output noise."""
    def info(self, message: str) -> None: pass
    def error(self, message: str) -> None: pass


class MockEmailService(IEmailService):
    """Captures sent emails for testing."""

    def __init__(self):
        self.sent: list[dict] = []

    def send(self, to: str, subject: str, body: str) -> None:
        self.sent.append({"to": to, "subject": subject, "body": body})
        print(f"[MockEmail] Sent to {to}: {subject}")


# High-level module — depends ONLY on abstractions
@dataclass
class OrderService:
    _db: IDatabase
    _email: IEmailService
    _logger: ILogger

    def place_order(self, user_id: str, item: str, price: float) -> str:
        self._logger.info(f"Placing order: user={user_id}, item={item}")
        order = {"user_id": user_id, "item": item, "price": price, "status": "placed"}
        order_id = self._db.save("orders", order)
        self._email.send(
            to=f"user_{user_id}@example.com",
            subject="Order Confirmation",
            body=f"Your order #{order_id} for {item} has been placed!",
        )
        self._logger.info(f"Order {order_id} placed successfully")
        return order_id

    def get_order(self, order_id: str) -> dict | None:
        return self._db.find_by_id("orders", order_id)

    def list_orders(self) -> list[dict]:
        return self._db.find_all("orders")

    def cancel_order(self, order_id: str) -> bool:
        order = self._db.find_by_id("orders", order_id)
        if not order:
            self._logger.error(f"Order {order_id} not found")
            return False
        success = self._db.delete("orders", order_id)
        if success:
            self._email.send(
                to=f"user_{order['user_id']}@example.com",
                subject="Order Cancelled",
                body=f"Order #{order_id} has been cancelled.",
            )
        return success


# ─── Dependency Injection Container (simple) ─────────────────────────────────

class ServiceContainer:
    """Minimal DI container — wires up the dependency graph."""

    def __init__(self, env: str = "production"):
        if env == "production":
            self._db = PostgresDatabase("postgresql://prod-host:5432/app")
        else:
            self._db = InMemoryDatabase()

        self._email = MockEmailService()
        self._logger = ConsoleLogger() if env == "production" else SilentLogger()

    def get_order_service(self) -> OrderService:
        return OrderService(
            _db=self._db,
            _email=self._email,
            _logger=self._logger,
        )


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== DIP Violation ===")
    bad = BadOrderService()
    bad.place_order(1, "Widget")

    print("\n=== DIP Correct: In-Memory (testing scenario) ===")
    db = InMemoryDatabase()
    email = MockEmailService()
    logger = ConsoleLogger()
    service = OrderService(_db=db, _email=email, _logger=logger)

    order_id = service.place_order("u1", "Laptop", 999.99)
    print(f"Order ID: {order_id}")
    print(f"Order: {service.get_order(order_id)}")

    service.place_order("u2", "Phone", 499.99)
    print(f"All orders: {service.list_orders()}")
    print(f"Emails sent: {len(email.sent)}")

    print("\n=== DIP Correct: DI Container ===")
    container = ServiceContainer(env="test")
    prod_service = container.get_order_service()
    prod_service.place_order("u3", "Keyboard", 149.99)
