"""
Abstraction — hiding implementation complexity behind a clean interface.

In Python, abstraction is achieved via:
  - ABC (Abstract Base Class) + @abstractmethod
  - Protocols (structural subtyping, Python 3.8+)

Abstract classes define the CONTRACT. Concrete classes fulfill it.
"""

from abc import ABC, abstractmethod
from typing import Protocol
import math


# ─── Abstract Base Class approach ────────────────────────────────────────────

class Shape(ABC):
    """Abstract class — cannot be instantiated directly."""

    @abstractmethod
    def area(self) -> float:
        """Every shape must know its area."""
        ...

    @abstractmethod
    def perimeter(self) -> float:
        """Every shape must know its perimeter."""
        ...

    # Concrete method on abstract class — shared behavior
    def describe(self) -> str:
        return (
            f"{self.__class__.__name__}: "
            f"area={self.area():.2f}, perimeter={self.perimeter():.2f}"
        )


class Circle(Shape):
    def __init__(self, radius: float):
        self.radius = radius

    def area(self) -> float:
        return math.pi * self.radius ** 2

    def perimeter(self) -> float:
        return 2 * math.pi * self.radius


class Rectangle(Shape):
    def __init__(self, width: float, height: float):
        self.width = width
        self.height = height

    def area(self) -> float:
        return self.width * self.height

    def perimeter(self) -> float:
        return 2 * (self.width + self.height)


class Triangle(Shape):
    def __init__(self, a: float, b: float, c: float):
        if a + b <= c or a + c <= b or b + c <= a:
            raise ValueError("Invalid triangle sides")
        self.a, self.b, self.c = a, b, c

    def area(self) -> float:
        s = self.perimeter() / 2  # Heron's formula
        return math.sqrt(s * (s - self.a) * (s - self.b) * (s - self.c))

    def perimeter(self) -> float:
        return self.a + self.b + self.c


# ─── Abstract class with partial implementation ───────────────────────────────

class DatabaseConnector(ABC):
    """Abstract connector — defines the protocol for all databases."""

    def __init__(self, host: str, port: int):
        self._host = host
        self._port = port
        self._connection = None

    # Template: connect flow is fixed, but _do_connect is customized
    def connect(self) -> None:
        print(f"Connecting to {self._host}:{self._port}...")
        self._do_connect()
        print("Connection established.")

    @abstractmethod
    def _do_connect(self) -> None:
        """Subclass-specific connection logic."""
        ...

    @abstractmethod
    def execute(self, query: str) -> list:
        """Run a query and return results."""
        ...

    @abstractmethod
    def disconnect(self) -> None:
        ...

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()
        return False


class PostgresConnector(DatabaseConnector):
    def _do_connect(self) -> None:
        self._connection = f"psycopg2://{self._host}:{self._port}"

    def execute(self, query: str) -> list:
        print(f"[Postgres] Executing: {query}")
        return [{"id": 1, "name": "Alice"}]

    def disconnect(self) -> None:
        self._connection = None
        print("Postgres connection closed.")


class MySQLConnector(DatabaseConnector):
    def _do_connect(self) -> None:
        self._connection = f"mysql://{self._host}:{self._port}"

    def execute(self, query: str) -> list:
        print(f"[MySQL] Executing: {query}")
        return [{"id": 2, "name": "Bob"}]

    def disconnect(self) -> None:
        self._connection = None
        print("MySQL connection closed.")


# ─── Protocol: structural subtyping (duck typing + type hints) ────────────────

class Drawable(Protocol):
    """Protocol = informal interface. No inheritance required."""
    def draw(self) -> None: ...
    def resize(self, factor: float) -> None: ...


class UICircle:
    def draw(self) -> None:
        print("Drawing circle on screen")

    def resize(self, factor: float) -> None:
        print(f"Resizing circle by {factor}x")


class UIButton:
    def draw(self) -> None:
        print("Drawing button on screen")

    def resize(self, factor: float) -> None:
        print(f"Resizing button by {factor}x")


def render_all(components: list[Drawable]) -> None:
    """Works with any object that satisfies Drawable — no explicit inheritance."""
    for c in components:
        c.draw()


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Shapes ===")
    shapes: list[Shape] = [
        Circle(5),
        Rectangle(4, 6),
        Triangle(3, 4, 5),
    ]
    for shape in shapes:
        print(shape.describe())

    # Cannot instantiate abstract class
    try:
        s = Shape()
    except TypeError as e:
        print(f"\nCannot instantiate abstract class: {e}")

    print("\n=== Database Connectors ===")
    with PostgresConnector("localhost", 5432) as db:
        results = db.execute("SELECT * FROM users")
        print(f"Results: {results}")

    print("\n=== Protocol / Structural Subtyping ===")
    components: list[Drawable] = [UICircle(), UIButton()]
    render_all(components)
