"""
Builder Pattern
Construct complex objects step by step. Separate construction from representation.

Solves the "telescoping constructor" anti-pattern.
Fluent interface (method chaining) is the most common Builder variation.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional
from enum import Enum, auto


# ─── Problem: Telescoping Constructor ─────────────────────────────────────────

class BadPizza:
    def __init__(
        self,
        size: str,
        crust: str,
        sauce: str,
        cheese: bool = True,
        pepperoni: bool = False,
        mushrooms: bool = False,
        olives: bool = False,
        onions: bool = False,
        extra_cheese: bool = False,
        thin_base: bool = False,
    ):
        # Caller must remember position of every argument — terrible UX
        pass


# ─── Solution: Builder Pattern ─────────────────────────────────────────────────

class PizzaSize(Enum):
    SMALL = "small (8\")"
    MEDIUM = "medium (12\")"
    LARGE = "large (16\")"


class CrustType(Enum):
    THIN = "thin crust"
    THICK = "thick crust"
    STUFFED = "stuffed crust"


@dataclass
class Pizza:
    size: PizzaSize
    crust: CrustType
    sauce: str
    cheese: bool
    toppings: list[str]

    def __str__(self) -> str:
        toppings_str = ", ".join(self.toppings) if self.toppings else "none"
        return (
            f"Pizza({self.size.value}, {self.crust.value}, "
            f"{self.sauce} sauce, cheese={self.cheese}, "
            f"toppings=[{toppings_str}])"
        )


class PizzaBuilder:
    """Fluent builder — methods return self for chaining."""

    def __init__(self):
        self._size = PizzaSize.MEDIUM
        self._crust = CrustType.THIN
        self._sauce = "tomato"
        self._cheese = True
        self._toppings: list[str] = []

    def size(self, size: PizzaSize) -> PizzaBuilder:
        self._size = size
        return self

    def crust(self, crust: CrustType) -> PizzaBuilder:
        self._crust = crust
        return self

    def sauce(self, sauce: str) -> PizzaBuilder:
        self._sauce = sauce
        return self

    def with_cheese(self) -> PizzaBuilder:
        self._cheese = True
        return self

    def without_cheese(self) -> PizzaBuilder:
        self._cheese = False
        return self

    def add_topping(self, topping: str) -> PizzaBuilder:
        self._toppings.append(topping)
        return self

    def build(self) -> Pizza:
        return Pizza(
            size=self._size,
            crust=self._crust,
            sauce=self._sauce,
            cheese=self._cheese,
            toppings=list(self._toppings),
        )


# ─── SQL Query Builder ─────────────────────────────────────────────────────────

class QueryBuilder:
    def __init__(self, table: str):
        self._table = table
        self._columns: list[str] = ["*"]
        self._conditions: list[str] = []
        self._order_by: Optional[str] = None
        self._order_dir: str = "ASC"
        self._limit: Optional[int] = None
        self._offset: Optional[int] = None
        self._joins: list[str] = []

    def select(self, *columns: str) -> QueryBuilder:
        self._columns = list(columns)
        return self

    def where(self, condition: str) -> QueryBuilder:
        self._conditions.append(condition)
        return self

    def join(self, table: str, on: str) -> QueryBuilder:
        self._joins.append(f"JOIN {table} ON {on}")
        return self

    def order_by(self, column: str, direction: str = "ASC") -> QueryBuilder:
        self._order_by = column
        self._order_dir = direction.upper()
        return self

    def limit(self, n: int) -> QueryBuilder:
        self._limit = n
        return self

    def offset(self, n: int) -> QueryBuilder:
        self._offset = n
        return self

    def build(self) -> str:
        parts = [f"SELECT {', '.join(self._columns)} FROM {self._table}"]

        if self._joins:
            parts.extend(self._joins)

        if self._conditions:
            parts.append(f"WHERE {' AND '.join(self._conditions)}")

        if self._order_by:
            parts.append(f"ORDER BY {self._order_by} {self._order_dir}")

        if self._limit is not None:
            parts.append(f"LIMIT {self._limit}")

        if self._offset is not None:
            parts.append(f"OFFSET {self._offset}")

        return " ".join(parts)


# ─── HTTP Request Builder ──────────────────────────────────────────────────────

@dataclass
class HttpRequest:
    method: str
    url: str
    headers: dict[str, str]
    params: dict[str, str]
    body: Optional[str]
    timeout: int

    def __str__(self) -> str:
        return (
            f"HttpRequest({self.method} {self.url}, "
            f"headers={self.headers}, timeout={self.timeout}s)"
        )


class HttpRequestBuilder:
    def __init__(self):
        self._method = "GET"
        self._url = ""
        self._headers: dict[str, str] = {}
        self._params: dict[str, str] = {}
        self._body: Optional[str] = None
        self._timeout = 30

    def get(self, url: str) -> HttpRequestBuilder:
        self._method = "GET"
        self._url = url
        return self

    def post(self, url: str) -> HttpRequestBuilder:
        self._method = "POST"
        self._url = url
        return self

    def put(self, url: str) -> HttpRequestBuilder:
        self._method = "PUT"
        self._url = url
        return self

    def delete(self, url: str) -> HttpRequestBuilder:
        self._method = "DELETE"
        self._url = url
        return self

    def header(self, key: str, value: str) -> HttpRequestBuilder:
        self._headers[key] = value
        return self

    def bearer_token(self, token: str) -> HttpRequestBuilder:
        return self.header("Authorization", f"Bearer {token}")

    def content_type(self, ct: str) -> HttpRequestBuilder:
        return self.header("Content-Type", ct)

    def param(self, key: str, value: str) -> HttpRequestBuilder:
        self._params[key] = value
        return self

    def body(self, content: str) -> HttpRequestBuilder:
        self._body = content
        return self

    def json_body(self, data: dict) -> HttpRequestBuilder:
        import json
        self.content_type("application/json")
        return self.body(json.dumps(data))

    def timeout(self, seconds: int) -> HttpRequestBuilder:
        self._timeout = seconds
        return self

    def build(self) -> HttpRequest:
        if not self._url:
            raise ValueError("URL is required")
        return HttpRequest(
            method=self._method,
            url=self._url,
            headers=dict(self._headers),
            params=dict(self._params),
            body=self._body,
            timeout=self._timeout,
        )


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Pizza Builder ===")
    margherita = (
        PizzaBuilder()
        .size(PizzaSize.LARGE)
        .crust(CrustType.THIN)
        .sauce("tomato")
        .with_cheese()
        .add_topping("basil")
        .build()
    )
    print(margherita)

    vegan = (
        PizzaBuilder()
        .size(PizzaSize.MEDIUM)
        .crust(CrustType.THICK)
        .sauce("pesto")
        .without_cheese()
        .add_topping("mushrooms")
        .add_topping("olives")
        .add_topping("spinach")
        .build()
    )
    print(vegan)

    print("\n=== SQL Query Builder ===")
    query = (
        QueryBuilder("users")
        .select("id", "name", "email")
        .join("orders", "users.id = orders.user_id")
        .where("users.active = TRUE")
        .where("orders.status = 'completed'")
        .order_by("name")
        .limit(10)
        .offset(20)
        .build()
    )
    print(query)

    print("\n=== HTTP Request Builder ===")
    request = (
        HttpRequestBuilder()
        .post("https://api.example.com/orders")
        .bearer_token("my-jwt-token")
        .json_body({"item": "Widget", "qty": 3})
        .timeout(60)
        .build()
    )
    print(request)
