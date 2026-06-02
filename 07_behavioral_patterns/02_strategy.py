"""
Strategy Pattern
Define a family of algorithms, encapsulate each one, and make them interchangeable.
Let the algorithm vary independently from clients that use it.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Callable


# ─── Sorting Strategy ─────────────────────────────────────────────────────────

class SortStrategy(ABC):
    @abstractmethod
    def sort(self, data: list) -> list: ...

    @property
    @abstractmethod
    def name(self) -> str: ...


class BubbleSortStrategy(SortStrategy):
    @property
    def name(self) -> str:
        return "BubbleSort O(n²)"

    def sort(self, data: list) -> list:
        arr = list(data)
        n = len(arr)
        for i in range(n):
            for j in range(0, n - i - 1):
                if arr[j] > arr[j + 1]:
                    arr[j], arr[j + 1] = arr[j + 1], arr[j]
        return arr


class QuickSortStrategy(SortStrategy):
    @property
    def name(self) -> str:
        return "QuickSort O(n log n)"

    def sort(self, data: list) -> list:
        arr = list(data)
        if len(arr) <= 1:
            return arr
        pivot = arr[len(arr) // 2]
        left = [x for x in arr if x < pivot]
        mid = [x for x in arr if x == pivot]
        right = [x for x in arr if x > pivot]
        return self.sort(left) + mid + self.sort(right)


class MergeSortStrategy(SortStrategy):
    @property
    def name(self) -> str:
        return "MergeSort O(n log n)"

    def sort(self, data: list) -> list:
        arr = list(data)
        if len(arr) <= 1:
            return arr
        mid = len(arr) // 2
        left = self.sort(arr[:mid])
        right = self.sort(arr[mid:])
        return self._merge(left, right)

    def _merge(self, left: list, right: list) -> list:
        result = []
        i = j = 0
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
        return result + left[i:] + right[j:]


class Sorter:
    """Context — delegates sorting to the strategy."""

    def __init__(self, strategy: SortStrategy):
        self._strategy = strategy

    def set_strategy(self, strategy: SortStrategy) -> None:
        """Swap strategy at runtime."""
        self._strategy = strategy

    def sort(self, data: list) -> list:
        print(f"Sorting with {self._strategy.name}")
        return self._strategy.sort(data)


# ─── Navigation / Routing Strategy ───────────────────────────────────────────

@dataclass
class Route:
    path: list[str]
    distance_km: float
    time_minutes: int
    transport: str

    def __str__(self) -> str:
        return (
            f"Route via {' → '.join(self.path)} "
            f"({self.distance_km:.1f}km, ~{self.time_minutes}min, {self.transport})"
        )


class RoutingStrategy(ABC):
    @abstractmethod
    def build_route(self, origin: str, destination: str) -> Route: ...


class DrivingStrategy(RoutingStrategy):
    def build_route(self, origin: str, destination: str) -> Route:
        return Route(
            path=[origin, "Highway A1", destination],
            distance_km=45.0,
            time_minutes=35,
            transport="car",
        )


class WalkingStrategy(RoutingStrategy):
    def build_route(self, origin: str, destination: str) -> Route:
        return Route(
            path=[origin, "Park Path", "Main St", destination],
            distance_km=5.0,
            time_minutes=60,
            transport="walking",
        )


class PublicTransitStrategy(RoutingStrategy):
    def build_route(self, origin: str, destination: str) -> Route:
        return Route(
            path=[origin, "Bus Stop 12", "Central Station", destination],
            distance_km=8.0,
            time_minutes=45,
            transport="bus/subway",
        )


class CyclingStrategy(RoutingStrategy):
    def build_route(self, origin: str, destination: str) -> Route:
        return Route(
            path=[origin, "Bike Lane", destination],
            distance_km=6.0,
            time_minutes=25,
            transport="bicycle",
        )


class Navigator:
    def __init__(self, strategy: RoutingStrategy):
        self._strategy = strategy

    def set_strategy(self, strategy: RoutingStrategy) -> None:
        self._strategy = strategy
        print(f"Switched to: {strategy.__class__.__name__}")

    def navigate(self, origin: str, destination: str) -> Route:
        return self._strategy.build_route(origin, destination)


# ─── Validation Strategy ──────────────────────────────────────────────────────

class ValidationStrategy(ABC):
    @abstractmethod
    def validate(self, value: str) -> tuple[bool, str]:
        """Returns (is_valid, error_message)."""
        ...


class EmailValidationStrategy(ValidationStrategy):
    def validate(self, value: str) -> tuple[bool, str]:
        import re
        if not re.match(r"[^@]+@[^@]+\.[^@]+", value):
            return False, f"Invalid email format: {value}"
        return True, ""


class PhoneValidationStrategy(ValidationStrategy):
    def validate(self, value: str) -> tuple[bool, str]:
        import re
        clean = re.sub(r"[\s\-\(\)]", "", value)
        if not re.match(r"^\+?[0-9]{10,14}$", clean):
            return False, f"Invalid phone: {value}"
        return True, ""


class ZipCodeValidationStrategy(ValidationStrategy):
    def validate(self, value: str) -> tuple[bool, str]:
        import re
        if not re.match(r"^\d{5}(-\d{4})?$", value):
            return False, f"Invalid ZIP: {value}"
        return True, ""


class Validator:
    def __init__(self, *strategies: ValidationStrategy):
        self._strategies = list(strategies)

    def validate(self, value: str) -> list[str]:
        errors = []
        for strategy in self._strategies:
            valid, error = strategy.validate(value)
            if not valid:
                errors.append(error)
        return errors


# ─── Strategy via Callable (Pythonic) ─────────────────────────────────────────

def apply_strategy(data: list, strategy: Callable[[list], list]) -> list:
    """Python allows functions as strategies — no class hierarchy needed."""
    return strategy(data)


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Strategy: Sorting ===")
    data = [64, 34, 25, 12, 22, 11, 90]
    sorter = Sorter(BubbleSortStrategy())
    print(sorter.sort(data))
    sorter.set_strategy(QuickSortStrategy())
    print(sorter.sort(data))
    sorter.set_strategy(MergeSortStrategy())
    print(sorter.sort(data))

    print("\n=== Strategy: Navigation ===")
    nav = Navigator(DrivingStrategy())
    print(nav.navigate("Home", "Office"))

    nav.set_strategy(PublicTransitStrategy())
    print(nav.navigate("Home", "Office"))

    nav.set_strategy(CyclingStrategy())
    print(nav.navigate("Home", "Office"))

    print("\n=== Strategy: Validation ===")
    email_validator = Validator(EmailValidationStrategy())
    errors = email_validator.validate("not-an-email")
    print(f"Email errors: {errors}")
    errors = email_validator.validate("alice@example.com")
    print(f"Email errors: {errors}")

    print("\n=== Pythonic Strategy (callable) ===")
    data = [3, 1, 4, 1, 5, 9, 2, 6]
    print(apply_strategy(data, sorted))
    print(apply_strategy(data, lambda x: sorted(x, reverse=True)))
