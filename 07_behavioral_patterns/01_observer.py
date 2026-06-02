"""
Observer Pattern
One-to-many dependency: when subject changes state, all observers are notified.

Also called: Publish-Subscribe, Event Listener, Reactive.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable
from enum import Enum, auto


# ─── Core Observer Interface ──────────────────────────────────────────────────

class Observer(ABC):
    @abstractmethod
    def update(self, subject: "Observable", event: str, data: Any) -> None: ...


class Observable:
    """Subject base class — manages observer registration and notification."""

    def __init__(self):
        self._observers: dict[str, list[Observer]] = {}

    def subscribe(self, event: str, observer: Observer) -> None:
        self._observers.setdefault(event, []).append(observer)

    def unsubscribe(self, event: str, observer: Observer) -> None:
        if event in self._observers:
            self._observers[event].remove(observer)

    def notify(self, event: str, data: Any = None) -> None:
        for observer in self._observers.get(event, []):
            observer.update(self, event, data)

    def notify_all(self, data: Any = None) -> None:
        """Notify all observers regardless of event."""
        seen = set()
        for observers in self._observers.values():
            for obs in observers:
                if id(obs) not in seen:
                    seen.add(id(obs))
                    obs.update(self, "*", data)


# ─── Example 1: Stock Market ──────────────────────────────────────────────────

class StockMarket(Observable):
    def __init__(self):
        super().__init__()
        self._prices: dict[str, float] = {}

    def set_price(self, symbol: str, price: float) -> None:
        old_price = self._prices.get(symbol)
        self._prices[symbol] = price
        self.notify("price_change", {
            "symbol": symbol,
            "price": price,
            "old_price": old_price,
            "change": price - (old_price or price),
        })

    def get_price(self, symbol: str) -> float:
        return self._prices.get(symbol, 0.0)


class StockAlertObserver(Observer):
    def __init__(self, name: str, symbol: str, threshold: float):
        self.name = name
        self._symbol = symbol
        self._threshold = threshold

    def update(self, subject: Observable, event: str, data: Any) -> None:
        if data["symbol"] == self._symbol and abs(data["change"]) >= self._threshold:
            direction = "↑" if data["change"] > 0 else "↓"
            print(
                f"[Alert:{self.name}] {self._symbol} moved {direction} "
                f"${abs(data['change']):.2f} to ${data['price']:.2f}"
            )


class StockPortfolioObserver(Observer):
    def __init__(self, holdings: dict[str, int]):
        self._holdings = holdings  # symbol → shares

    def update(self, subject: Observable, event: str, data: Any) -> None:
        symbol = data["symbol"]
        if symbol in self._holdings and data["old_price"]:
            shares = self._holdings[symbol]
            pnl = shares * data["change"]
            print(f"[Portfolio] {symbol} change: ${pnl:+.2f} ({shares} shares)")


# ─── Example 2: Event Bus (generic pub/sub) ───────────────────────────────────

class EventBus:
    """Decoupled pub/sub — observers don't even need to know about the publisher."""

    def __init__(self):
        self._subscribers: dict[str, list[Callable]] = {}

    def subscribe(self, event_type: str, handler: Callable) -> None:
        self._subscribers.setdefault(event_type, []).append(handler)

    def unsubscribe(self, event_type: str, handler: Callable) -> None:
        if event_type in self._subscribers:
            self._subscribers[event_type].remove(handler)

    def publish(self, event_type: str, payload: Any = None) -> None:
        for handler in self._subscribers.get(event_type, []):
            handler(payload)


# ─── Example 3: Order Status System ──────────────────────────────────────────

class OrderStatus(Enum):
    PLACED = auto()
    CONFIRMED = auto()
    SHIPPED = auto()
    DELIVERED = auto()
    CANCELLED = auto()


@dataclass
class Order:
    order_id: str
    customer_email: str
    item: str
    amount: float
    status: OrderStatus = OrderStatus.PLACED


class OrderService(Observable):
    def __init__(self):
        super().__init__()
        self._orders: dict[str, Order] = {}

    def create_order(self, order: Order) -> None:
        self._orders[order.order_id] = order
        self.notify("order_created", order)

    def update_status(self, order_id: str, new_status: OrderStatus) -> None:
        order = self._orders.get(order_id)
        if not order:
            raise ValueError(f"Order {order_id} not found")
        old_status = order.status
        order.status = new_status
        self.notify("status_changed", {
            "order": order,
            "old_status": old_status,
            "new_status": new_status,
        })


class EmailNotificationObserver(Observer):
    def update(self, subject: Observable, event: str, data: Any) -> None:
        if event == "order_created":
            order: Order = data
            print(f"[Email → {order.customer_email}] Order {order.order_id} placed for {order.item}")
        elif event == "status_changed":
            order = data["order"]
            new = data["new_status"].name
            print(f"[Email → {order.customer_email}] Order {order.order_id} is now {new}")


class InventoryObserver(Observer):
    def update(self, subject: Observable, event: str, data: Any) -> None:
        if event == "order_created":
            order: Order = data
            print(f"[Inventory] Reserved stock for: {order.item}")
        elif event == "status_changed" and data["new_status"] == OrderStatus.CANCELLED:
            order = data["order"]
            print(f"[Inventory] Released stock for: {order.item}")


class AnalyticsObserver(Observer):
    def __init__(self):
        self._total_revenue = 0.0
        self._order_count = 0

    def update(self, subject: Observable, event: str, data: Any) -> None:
        if event == "order_created":
            self._order_count += 1
            self._total_revenue += data.amount
        elif event == "status_changed" and data["new_status"] == OrderStatus.CANCELLED:
            self._order_count -= 1
            self._total_revenue -= data["order"].amount

    def report(self) -> None:
        print(f"[Analytics] Orders: {self._order_count}, Revenue: ${self._total_revenue:.2f}")


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Observer: Stock Market ===")
    market = StockMarket()

    alert = StockAlertObserver("Alice", "AAPL", threshold=5.0)
    portfolio = StockPortfolioObserver({"AAPL": 100, "GOOGL": 50})

    market.subscribe("price_change", alert)
    market.subscribe("price_change", portfolio)

    market.set_price("AAPL", 180.00)
    market.set_price("AAPL", 188.00)  # triggers alert (change > $5)
    market.set_price("GOOGL", 140.00)
    market.set_price("GOOGL", 142.00)

    print("\n=== Observer: Event Bus ===")
    bus = EventBus()

    bus.subscribe("user.registered", lambda d: print(f"[Welcome Email] to {d['email']}"))
    bus.subscribe("user.registered", lambda d: print(f"[Analytics] New user: {d['name']}"))
    bus.subscribe("user.login", lambda d: print(f"[Security] Login from {d['ip']}"))

    bus.publish("user.registered", {"name": "Alice", "email": "alice@example.com"})
    bus.publish("user.login", {"user": "alice", "ip": "1.2.3.4"})

    print("\n=== Observer: Order Lifecycle ===")
    order_svc = OrderService()
    analytics = AnalyticsObserver()

    order_svc.subscribe("order_created", EmailNotificationObserver())
    order_svc.subscribe("order_created", InventoryObserver())
    order_svc.subscribe("order_created", analytics)
    order_svc.subscribe("status_changed", EmailNotificationObserver())
    order_svc.subscribe("status_changed", InventoryObserver())
    order_svc.subscribe("status_changed", analytics)

    o1 = Order("ORD-001", "alice@example.com", "Laptop", 999.99)
    o2 = Order("ORD-002", "bob@example.com", "Phone", 599.99)

    order_svc.create_order(o1)
    order_svc.create_order(o2)
    order_svc.update_status("ORD-001", OrderStatus.SHIPPED)
    order_svc.update_status("ORD-002", OrderStatus.CANCELLED)
    analytics.report()
