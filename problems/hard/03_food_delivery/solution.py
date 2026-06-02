"""
Food Delivery System — Complete LLD Solution

Patterns: State (Order lifecycle), Observer (notifications),
          Strategy (delivery agent assignment), Facade (FoodDeliveryService)
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum, auto
from typing import Optional, Callable
import uuid


# ─── Enums ────────────────────────────────────────────────────────────────────

class OrderStatus(Enum):
    PLACED = auto()
    ACCEPTED = auto()
    PREPARING = auto()
    READY_FOR_PICKUP = auto()
    OUT_FOR_DELIVERY = auto()
    DELIVERED = auto()
    REJECTED = auto()
    CANCELLED = auto()


class AgentStatus(Enum):
    AVAILABLE = auto()
    ON_DELIVERY = auto()
    OFFLINE = auto()


class CuisineType(Enum):
    INDIAN = "Indian"
    CHINESE = "Chinese"
    ITALIAN = "Italian"
    MEXICAN = "Mexican"
    AMERICAN = "American"
    CONTINENTAL = "Continental"


# ─── Menu ─────────────────────────────────────────────────────────────────────

@dataclass
class MenuItem:
    item_id: str
    name: str
    price: float
    category: str  # Starter, Main Course, Dessert, Beverage
    is_vegetarian: bool
    description: str = ""

    def __repr__(self) -> str:
        veg = "🥗" if self.is_vegetarian else "🍗"
        return f"{veg} {self.name} (${self.price:.2f})"


class Menu:
    def __init__(self):
        self._items: dict[str, MenuItem] = {}

    def add_item(self, item: MenuItem) -> None:
        self._items[item.item_id] = item

    def remove_item(self, item_id: str) -> None:
        self._items.pop(item_id, None)

    def get_item(self, item_id: str) -> Optional[MenuItem]:
        return self._items.get(item_id)

    def search(self, query: str) -> list[MenuItem]:
        q = query.lower()
        return [i for i in self._items.values() if q in i.name.lower()]

    def by_category(self, category: str) -> list[MenuItem]:
        return [i for i in self._items.values() if i.category.lower() == category.lower()]

    @property
    def items(self) -> list[MenuItem]:
        return list(self._items.values())


# ─── Restaurant ───────────────────────────────────────────────────────────────

class Restaurant:
    def __init__(
        self,
        restaurant_id: str,
        name: str,
        cuisine: CuisineType,
        address: str,
        avg_prep_minutes: int = 30,
    ):
        self.restaurant_id = restaurant_id
        self.name = name
        self.cuisine = cuisine
        self.address = address
        self.avg_prep_minutes = avg_prep_minutes
        self.menu = Menu()
        self._ratings: list[float] = []
        self._is_open = True

    @property
    def rating(self) -> float:
        return sum(self._ratings) / len(self._ratings) if self._ratings else 0.0

    def add_rating(self, score: float) -> None:
        self._ratings.append(max(1.0, min(5.0, score)))

    def open(self) -> None:
        self._is_open = True

    def close(self) -> None:
        self._is_open = False

    @property
    def is_open(self) -> bool:
        return self._is_open

    def __repr__(self) -> str:
        stars = f"⭐{self.rating:.1f}" if self._ratings else "no ratings"
        return f"Restaurant({self.name!r}, {self.cuisine.value}, {stars})"


# ─── Customer ─────────────────────────────────────────────────────────────────

class Customer:
    def __init__(self, customer_id: str, name: str, email: str, phone: str, address: str):
        self.customer_id = customer_id
        self.name = name
        self.email = email
        self.phone = phone
        self.address = address
        self._order_history: list[str] = []

    def add_order(self, order_id: str) -> None:
        self._order_history.append(order_id)

    def __repr__(self) -> str:
        return f"Customer({self.name!r})"


# ─── Delivery Agent ───────────────────────────────────────────────────────────

class DeliveryAgent:
    def __init__(self, agent_id: str, name: str, phone: str, vehicle: str):
        self.agent_id = agent_id
        self.name = name
        self.phone = phone
        self.vehicle = vehicle
        self.status = AgentStatus.AVAILABLE
        self._ratings: list[float] = []
        self._deliveries: int = 0

    @property
    def rating(self) -> float:
        return sum(self._ratings) / len(self._ratings) if self._ratings else 5.0

    def add_rating(self, score: float) -> None:
        self._ratings.append(max(1.0, min(5.0, score)))

    def __repr__(self) -> str:
        return f"Agent({self.name}, ⭐{self.rating:.1f}, {self.status.name})"


# ─── Order Item ───────────────────────────────────────────────────────────────

@dataclass
class OrderItem:
    menu_item: MenuItem
    quantity: int

    @property
    def subtotal(self) -> float:
        return self.menu_item.price * self.quantity

    def __repr__(self) -> str:
        return f"{self.quantity}x {self.menu_item.name} = ${self.subtotal:.2f}"


# ─── Order ────────────────────────────────────────────────────────────────────

class Order:
    def __init__(
        self,
        customer: Customer,
        restaurant: Restaurant,
        items: list[OrderItem],
        delivery_address: str,
    ):
        self.order_id = str(uuid.uuid4())[:8]
        self.customer = customer
        self.restaurant = restaurant
        self.items = items
        self.delivery_address = delivery_address
        self.status = OrderStatus.PLACED
        self.placed_at = datetime.now()
        self.estimated_delivery = datetime.now() + timedelta(minutes=45)
        self.agent: Optional[DeliveryAgent] = None
        self._status_history: list[tuple[OrderStatus, datetime]] = [
            (OrderStatus.PLACED, self.placed_at)
        ]
        self._listeners: list[Callable] = []
        self.customer_rating: Optional[float] = None
        self.agent_rating: Optional[float] = None

    @property
    def total_amount(self) -> float:
        subtotal = sum(item.subtotal for item in self.items)
        delivery_fee = 30.0
        tax = subtotal * 0.05
        return subtotal + delivery_fee + tax

    def subscribe(self, listener: Callable) -> None:
        self._listeners.append(listener)

    def _transition(self, new_status: OrderStatus) -> None:
        old = self.status
        self.status = new_status
        self._status_history.append((new_status, datetime.now()))
        print(f"  [Order {self.order_id}] {old.name} → {new_status.name}")
        for listener in self._listeners:
            listener(self, old, new_status)

    def accept(self) -> bool:
        if self.status != OrderStatus.PLACED:
            return False
        self._transition(OrderStatus.ACCEPTED)
        return True

    def reject(self, reason: str = "") -> bool:
        if self.status != OrderStatus.PLACED:
            return False
        self._transition(OrderStatus.REJECTED)
        if reason:
            print(f"  Reason: {reason}")
        return True

    def start_preparing(self) -> bool:
        if self.status != OrderStatus.ACCEPTED:
            return False
        self._transition(OrderStatus.PREPARING)
        return True

    def mark_ready(self) -> bool:
        if self.status != OrderStatus.PREPARING:
            return False
        self._transition(OrderStatus.READY_FOR_PICKUP)
        return True

    def assign_agent(self, agent: DeliveryAgent) -> bool:
        if self.status != OrderStatus.READY_FOR_PICKUP:
            return False
        self.agent = agent
        agent.status = AgentStatus.ON_DELIVERY
        self._transition(OrderStatus.OUT_FOR_DELIVERY)
        return True

    def mark_delivered(self) -> bool:
        if self.status != OrderStatus.OUT_FOR_DELIVERY:
            return False
        self._transition(OrderStatus.DELIVERED)
        if self.agent:
            self.agent.status = AgentStatus.AVAILABLE
            self.agent._deliveries += 1
        return True

    def cancel(self, reason: str = "") -> bool:
        if self.status in (OrderStatus.DELIVERED, OrderStatus.CANCELLED, OrderStatus.REJECTED):
            return False
        self._transition(OrderStatus.CANCELLED)
        if self.agent:
            self.agent.status = AgentStatus.AVAILABLE
        return True

    def rate_restaurant(self, score: float) -> None:
        self.customer_rating = score
        self.restaurant.add_rating(score)

    def rate_agent(self, score: float) -> None:
        if self.agent:
            self.agent_rating = score
            self.agent.add_rating(score)

    def __repr__(self) -> str:
        return (
            f"Order({self.order_id}, {self.restaurant.name!r}, "
            f"{len(self.items)} items, ${self.total_amount:.2f}, {self.status.name})"
        )


# ─── Agent Assignment Strategy ────────────────────────────────────────────────

class AgentAssigner(ABC):
    @abstractmethod
    def assign(self, agents: list[DeliveryAgent], order: Order) -> Optional[DeliveryAgent]: ...


class NearestAgentAssigner(AgentAssigner):
    def assign(self, agents: list[DeliveryAgent], order: Order) -> Optional[DeliveryAgent]:
        available = [a for a in agents if a.status == AgentStatus.AVAILABLE]
        return available[0] if available else None


class HighestRatedAgentAssigner(AgentAssigner):
    def assign(self, agents: list[DeliveryAgent], order: Order) -> Optional[DeliveryAgent]:
        available = [a for a in agents if a.status == AgentStatus.AVAILABLE]
        return max(available, key=lambda a: a.rating) if available else None


# ─── Food Delivery Service (Facade) ──────────────────────────────────────────

class FoodDeliveryService:
    _instance: Optional["FoodDeliveryService"] = None

    def __new__(cls) -> "FoodDeliveryService":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self._restaurants: list[Restaurant] = []
            self._agents: list[DeliveryAgent] = []
            self._orders: dict[str, Order] = {}
            self._assigner: AgentAssigner = NearestAgentAssigner()

    @classmethod
    def reset(cls) -> None:
        cls._instance = None

    def register_restaurant(self, restaurant: Restaurant) -> None:
        self._restaurants.append(restaurant)

    def register_agent(self, agent: DeliveryAgent) -> None:
        self._agents.append(agent)

    def search_restaurants(
        self,
        cuisine: Optional[CuisineType] = None,
        min_rating: float = 0.0,
        query: str = "",
    ) -> list[Restaurant]:
        results = [r for r in self._restaurants if r.is_open]
        if cuisine:
            results = [r for r in results if r.cuisine == cuisine]
        if min_rating > 0:
            results = [r for r in results if r.rating >= min_rating]
        if query:
            q = query.lower()
            results = [r for r in results if q in r.name.lower()]
        return results

    def place_order(
        self,
        customer: Customer,
        restaurant: Restaurant,
        item_requests: list[tuple[str, int]],  # (item_id, qty)
    ) -> Optional[Order]:
        if not restaurant.is_open:
            print(f"  {restaurant.name} is closed")
            return None

        items = []
        for item_id, qty in item_requests:
            item = restaurant.menu.get_item(item_id)
            if not item:
                print(f"  Item {item_id} not found in {restaurant.name}'s menu")
                return None
            items.append(OrderItem(item, qty))

        order = Order(customer, restaurant, items, customer.address)

        def on_status_change(order, old, new):
            print(f"  [Notification → {customer.name}] Order {order.order_id}: {new.name}")

        order.subscribe(on_status_change)
        self._orders[order.order_id] = order
        customer.add_order(order.order_id)
        print(f"  Order placed: {order}")
        return order

    def restaurant_accepts(self, order_id: str) -> bool:
        order = self._orders.get(order_id)
        if not order:
            return False
        if order.accept():
            order.start_preparing()
            return True
        return False

    def mark_order_ready(self, order_id: str) -> bool:
        order = self._orders.get(order_id)
        if not order:
            return False
        if order.mark_ready():
            agent = self._assigner.assign(self._agents, order)
            if agent:
                order.assign_agent(agent)
                print(f"  Assigned agent: {agent.name}")
            else:
                print(f"  No agents available — order will wait")
            return True
        return False

    def mark_delivered(self, order_id: str) -> bool:
        order = self._orders.get(order_id)
        if not order:
            return False
        return order.mark_delivered()

    def cancel_order(self, order_id: str) -> bool:
        order = self._orders.get(order_id)
        if not order:
            return False
        return order.cancel()


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    FoodDeliveryService.reset()
    service = FoodDeliveryService()

    # Setup restaurants
    biryani_hut = Restaurant("R001", "Biryani Hut", CuisineType.INDIAN, "Andheri, Mumbai", 25)
    biryani_hut.menu.add_item(MenuItem("I001", "Chicken Biryani", 220.0, "Main Course", False))
    biryani_hut.menu.add_item(MenuItem("I002", "Paneer Biryani", 180.0, "Main Course", True))
    biryani_hut.menu.add_item(MenuItem("I003", "Raita", 40.0, "Sides", True))
    biryani_hut.menu.add_item(MenuItem("I004", "Gulab Jamun", 60.0, "Dessert", True))
    service.register_restaurant(biryani_hut)

    # Agents
    agent1 = DeliveryAgent("A001", "Ravi", "+91-9111111111", "Bike")
    agent2 = DeliveryAgent("A002", "Suresh", "+91-9222222222", "Scooter")
    service.register_agent(agent1)
    service.register_agent(agent2)

    # Customer
    alice = Customer("C001", "Alice", "alice@example.com", "+91-9876543210", "Bandra, Mumbai")

    print("=== Search Restaurants ===")
    results = service.search_restaurants(cuisine=CuisineType.INDIAN)
    for r in results:
        print(f"  {r}")
        for item in r.menu.items:
            print(f"    {item}")

    print("\n=== Place Order ===")
    order = service.place_order(
        alice,
        biryani_hut,
        [("I001", 2), ("I003", 1), ("I004", 2)],
    )

    print(f"\nOrder total: ${order.total_amount:.2f}")
    print(f"Items:")
    for item in order.items:
        print(f"  {item}")

    print("\n=== Order Lifecycle ===")
    service.restaurant_accepts(order.order_id)
    service.mark_order_ready(order.order_id)
    service.mark_delivered(order.order_id)

    print("\n=== Rating ===")
    order.rate_restaurant(4.5)
    order.rate_agent(5.0)
    print(f"  Restaurant rating: {biryani_hut.rating:.1f}")
    print(f"  Agent rating: {agent1.rating:.1f}")

    print(f"\nFinal order: {order}")
