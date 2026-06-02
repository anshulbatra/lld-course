"""
Cohesion and Coupling — fundamental metrics of code quality.

High Cohesion + Low Coupling = well-designed, maintainable code.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


# ════════════════════════════════════════════════════════════════════
# COHESION
# ════════════════════════════════════════════════════════════════════

# ─── Low Cohesion (BAD) ───────────────────────────────────────────

class BadUtilityClass:
    """God utility — no unifying purpose. Every method is unrelated."""

    def send_email(self, to: str, body: str) -> None:
        print(f"Sending email to {to}")

    def format_date(self, date: str) -> str:
        return date.replace("-", "/")

    def hash_password(self, password: str) -> str:
        return f"hashed_{password}"

    def sort_list(self, lst: list) -> list:
        return sorted(lst)

    def parse_xml(self, xml: str) -> dict:
        return {}

    def calculate_tax(self, income: float) -> float:
        return income * 0.2

    def validate_email(self, email: str) -> bool:
        return "@" in email


# ─── High Cohesion (GOOD) ─────────────────────────────────────────

class PasswordService:
    """One purpose: everything about passwords."""

    PEPPER = "secret_pepper"

    def hash(self, password: str) -> str:
        return f"bcrypt_{password + self.PEPPER}"

    def verify(self, password: str, hashed: str) -> bool:
        return self.hash(password) == hashed

    def is_strong(self, password: str) -> bool:
        return (
            len(password) >= 8
            and any(c.isupper() for c in password)
            and any(c.isdigit() for c in password)
        )

    def generate_reset_token(self) -> str:
        import secrets
        return secrets.token_urlsafe(32)


class EmailValidator:
    """One purpose: email validation."""

    def is_valid(self, email: str) -> bool:
        import re
        return bool(re.match(r"[^@]+@[^@]+\.[^@]+", email))

    def normalize(self, email: str) -> str:
        return email.lower().strip()

    def extract_domain(self, email: str) -> str:
        return email.split("@")[1] if "@" in email else ""


class TaxCalculator:
    """One purpose: tax calculations."""

    BRACKETS = [(9950, 0.10), (40525, 0.12), (86375, 0.22), (float("inf"), 0.24)]

    def calculate(self, income: float) -> float:
        tax = 0.0
        prev = 0
        for bracket, rate in self.BRACKETS:
            if income <= bracket:
                tax += (income - prev) * rate
                break
            tax += (bracket - prev) * rate
            prev = bracket
        return tax

    def effective_rate(self, income: float) -> float:
        return self.calculate(income) / income if income > 0 else 0


# ════════════════════════════════════════════════════════════════════
# COUPLING
# ════════════════════════════════════════════════════════════════════

# ─── Tight Coupling (BAD) ─────────────────────────────────────────

class MySQLOrderRepository:
    def save_order(self, order: dict) -> str:
        print(f"[MySQL] INSERT orders: {order}")
        return "mysql_id_123"

    def get_total(self, order_id: str) -> float:
        return 99.99


class BadOrderService:
    """Directly depends on concrete MySQLOrderRepository."""

    def __init__(self):
        self._repo = MySQLOrderRepository()  # tightly coupled!

    def process_order(self, user_id: str, items: list) -> dict:
        order = {"user_id": user_id, "items": items}
        order_id = self._repo.save_order(order)
        total = self._repo.get_total(order_id)
        return {"order_id": order_id, "total": total}


# ─── Loose Coupling (GOOD) ────────────────────────────────────────

class IOrderRepository(ABC):
    @abstractmethod
    def save(self, order: dict) -> str: ...

    @abstractmethod
    def get_total(self, order_id: str) -> float: ...


class MySQLRepository(IOrderRepository):
    def save(self, order: dict) -> str:
        print(f"[MySQL] INSERT: {order}")
        return "mysql_id_123"

    def get_total(self, order_id: str) -> float:
        return 99.99


class MongoRepository(IOrderRepository):
    def save(self, order: dict) -> str:
        print(f"[MongoDB] insertOne: {order}")
        return "mongo_id_abc"

    def get_total(self, order_id: str) -> float:
        return 88.50


class InMemoryOrderRepository(IOrderRepository):
    def __init__(self):
        self._orders: dict[str, dict] = {}

    def save(self, order: dict) -> str:
        id_ = f"id_{len(self._orders) + 1}"
        self._orders[id_] = {**order, "id": id_}
        return id_

    def get_total(self, order_id: str) -> float:
        order = self._orders.get(order_id, {})
        return sum(item.get("price", 0) for item in order.get("items", []))


class GoodOrderService:
    """Depends only on the interface — can work with any repository."""

    def __init__(self, repository: IOrderRepository):
        self._repo = repository  # injected

    def process_order(self, user_id: str, items: list) -> dict:
        order = {"user_id": user_id, "items": items}
        order_id = self._repo.save(order)
        total = self._repo.get_total(order_id)
        return {"order_id": order_id, "total": total}


# ─── Law of Demeter ───────────────────────────────────────────────

@dataclass
class Address:
    street: str
    city: str
    zip_code: str


@dataclass
class Customer:
    name: str
    email: str
    address: Address

    def get_address(self) -> Address:
        return self.address

    def get_shipping_city(self) -> str:
        """Exposes only what others need — doesn't expose Address structure."""
        return self.address.city


class BadShippingService:
    def ship(self, customer: Customer) -> None:
        # Violates LoD: chained access into Customer's internal Address
        city = customer.get_address().city
        zip_code = customer.get_address().zip_code
        print(f"Shipping to {city}, {zip_code}")
        # If Address gains a ZipCode class: customer.address.zip_code.code -> breaks


class GoodShippingService:
    def ship(self, customer: Customer, address: Address) -> None:
        # Address injected directly — no chain traversal
        print(f"Shipping to {address.city}, {address.zip_code}")


# ─── Message Coupling (lowest coupling) ──────────────────────────

class EventBus:
    def __init__(self):
        self._handlers: dict[str, list] = {}

    def subscribe(self, event: str, handler) -> None:
        self._handlers.setdefault(event, []).append(handler)

    def publish(self, event: str, data: Any = None) -> None:
        for handler in self._handlers.get(event, []):
            handler(data)


class OrderEventService:
    def __init__(self, bus: EventBus):
        self._bus = bus

    def place_order(self, order: dict) -> None:
        print(f"Order placed: {order}")
        self._bus.publish("order.placed", order)


class InventoryEventHandler:
    def on_order_placed(self, order: dict) -> None:
        print(f"[Inventory] Reserving stock for: {order}")


class EmailEventHandler:
    def on_order_placed(self, order: dict) -> None:
        print(f"[Email] Confirmation sent for order: {order.get('id')}")


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Cohesion: Password Service ===")
    pwd_svc = PasswordService()
    h = pwd_svc.hash("mypassword")
    print(f"Hash: {h}")
    print(f"Verify: {pwd_svc.verify('mypassword', h)}")
    print(f"Strong: {pwd_svc.is_strong('Abc12345')}")

    print("\n=== Coupling: Loose ===")
    # Swap repository without touching OrderService
    services = [
        GoodOrderService(MySQLRepository()),
        GoodOrderService(MongoRepository()),
        GoodOrderService(InMemoryOrderRepository()),
    ]
    items = [{"name": "Widget", "price": 49.99}]
    for svc in services:
        result = svc.process_order("u1", items)
        print(f"  {result}")

    print("\n=== Message Coupling ===")
    bus = EventBus()
    inventory_handler = InventoryEventHandler()
    email_handler = EmailEventHandler()
    bus.subscribe("order.placed", inventory_handler.on_order_placed)
    bus.subscribe("order.placed", email_handler.on_order_placed)

    order_svc = OrderEventService(bus)
    order_svc.place_order({"id": "ORD-001", "item": "Laptop"})
    # OrderService and handlers have ZERO knowledge of each other
