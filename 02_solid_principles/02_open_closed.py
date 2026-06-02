"""
Open/Closed Principle (OCP)
"Software entities should be open for extension, closed for modification."

Adding new behavior = add new class, NOT edit existing ones.
The key tool: polymorphism + abstraction.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


# ─── VIOLATION: Adding a new discount type requires editing existing code ─────

class BadDiscountCalculator:
    def calculate(self, price: float, customer_type: str) -> float:
        if customer_type == "regular":
            return price
        elif customer_type == "premium":
            return price * 0.9   # 10% off
        elif customer_type == "vip":
            return price * 0.8   # 20% off
        # Need to add "employee"? Must edit this function!
        else:
            return price


# ─── CORRECT: New discount types extend without modifying ─────────────────────

@dataclass
class Order:
    items: list[tuple[str, float]]  # (name, price)

    @property
    def subtotal(self) -> float:
        return sum(price for _, price in self.items)


class DiscountStrategy(ABC):
    @abstractmethod
    def apply(self, order: Order) -> float:
        """Return the discounted total."""
        ...

    @property
    @abstractmethod
    def description(self) -> str: ...


class NoDiscount(DiscountStrategy):
    def apply(self, order: Order) -> float:
        return order.subtotal

    @property
    def description(self) -> str:
        return "No discount"


class PercentageDiscount(DiscountStrategy):
    def __init__(self, percent: float):
        self._percent = percent

    def apply(self, order: Order) -> float:
        return order.subtotal * (1 - self._percent / 100)

    @property
    def description(self) -> str:
        return f"{self._percent}% off"


class FixedAmountDiscount(DiscountStrategy):
    def __init__(self, amount: float):
        self._amount = amount

    def apply(self, order: Order) -> float:
        return max(0.0, order.subtotal - self._amount)

    @property
    def description(self) -> str:
        return f"${self._amount:.2f} off"


class BuyOneGetOneFree(DiscountStrategy):
    """BOGO: cheapest item in the order is free."""

    def apply(self, order: Order) -> float:
        if len(order.items) < 2:
            return order.subtotal
        prices = sorted([p for _, p in order.items])
        return order.subtotal - prices[0]  # free cheapest item

    @property
    def description(self) -> str:
        return "Buy one get one free (cheapest item free)"


# New type added later — zero changes to existing code:
class SeasonalDiscount(DiscountStrategy):
    def __init__(self, base_strategy: DiscountStrategy, extra_percent: float):
        self._base = base_strategy
        self._extra = extra_percent

    def apply(self, order: Order) -> float:
        base_price = self._base.apply(order)
        return base_price * (1 - self._extra / 100)

    @property
    def description(self) -> str:
        return f"{self._base.description} + {self._extra}% seasonal"


class PriceCalculator:
    """Closed to modification — works with any current or future discount."""

    def calculate(self, order: Order, strategy: DiscountStrategy) -> float:
        total = strategy.apply(order)
        print(f"  Strategy: {strategy.description}")
        print(f"  Subtotal: ${order.subtotal:.2f}")
        print(f"  Total:    ${total:.2f}")
        return total


# ─── OCP in report generation ─────────────────────────────────────────────────

class ReportFormatter(ABC):
    @abstractmethod
    def format(self, data: dict) -> str: ...


class JSONFormatter(ReportFormatter):
    def format(self, data: dict) -> str:
        import json
        return json.dumps(data, indent=2)


class CSVFormatter(ReportFormatter):
    def format(self, data: dict) -> str:
        lines = [",".join(data.keys()), ",".join(str(v) for v in data.values())]
        return "\n".join(lines)


class HTMLFormatter(ReportFormatter):
    def format(self, data: dict) -> str:
        rows = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in data.items())
        return f"<table>{rows}</table>"


class ReportGenerator:
    """Never needs to change when new formatters are added."""

    def generate(self, data: dict, formatter: ReportFormatter) -> str:
        return formatter.format(data)


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== OCP Violation ===")
    bad = BadDiscountCalculator()
    print(f"Regular: ${bad.calculate(100, 'regular'):.2f}")
    print(f"VIP:     ${bad.calculate(100, 'vip'):.2f}")

    print("\n=== OCP Correct: Discount Strategies ===")
    order = Order([("Shoes", 80.0), ("Shirt", 30.0), ("Hat", 20.0)])
    calc = PriceCalculator()

    strategies: list[DiscountStrategy] = [
        NoDiscount(),
        PercentageDiscount(20),
        FixedAmountDiscount(15),
        BuyOneGetOneFree(),
        SeasonalDiscount(PercentageDiscount(10), 5),
    ]
    for strategy in strategies:
        print()
        calc.calculate(order, strategy)

    print("\n=== OCP Correct: Report Formatters ===")
    generator = ReportGenerator()
    data = {"name": "Alice", "score": 95, "grade": "A"}
    print(generator.generate(data, JSONFormatter()))
    print()
    print(generator.generate(data, CSVFormatter()))
    print()
    print(generator.generate(data, HTMLFormatter()))
