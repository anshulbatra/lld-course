"""
Liskov Substitution Principle (LSP)
"Subtypes must be substitutable for their base types."

Barbara Liskov, 1987: If S is a subtype of T, objects of T may be replaced
with objects of S without altering program correctness.

Practical rule: a subclass should strengthen postconditions and
weaken preconditions — never the reverse.
"""

from abc import ABC, abstractmethod


# ─── CLASSIC VIOLATION: Rectangle → Square ────────────────────────────────────

class BadRectangle:
    def __init__(self, width: float, height: float):
        self._width = width
        self._height = height

    def set_width(self, w: float) -> None:
        self._width = w

    def set_height(self, h: float) -> None:
        self._height = h

    def area(self) -> float:
        return self._width * self._height


class BadSquare(BadRectangle):
    """Square IS-A Rectangle mathematically, but NOT behaviorally."""

    def set_width(self, w: float) -> None:
        self._width = w
        self._height = w   # Must keep sides equal — CHANGES postcondition!

    def set_height(self, h: float) -> None:
        self._height = h
        self._width = h    # Must keep sides equal — CHANGES postcondition!


def test_rectangle_contract(rect: BadRectangle) -> None:
    """This function should work with ANY Rectangle, including subtypes."""
    rect.set_width(5)
    rect.set_height(10)
    expected = 50
    actual = rect.area()
    status = "PASS" if actual == expected else "FAIL"
    print(f"[{status}] area={actual}, expected={expected} ({rect.__class__.__name__})")


# ─── FIX: Don't use inheritance for Square ────────────────────────────────────

class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...

    @abstractmethod
    def perimeter(self) -> float: ...


class Rectangle(Shape):
    def __init__(self, width: float, height: float):
        self._width = width
        self._height = height

    def area(self) -> float:
        return self._width * self._height

    def perimeter(self) -> float:
        return 2 * (self._width + self._height)

    def __repr__(self) -> str:
        return f"Rectangle({self._width}x{self._height})"


class Square(Shape):
    """Square is its own type — not derived from Rectangle."""

    def __init__(self, side: float):
        self._side = side

    def area(self) -> float:
        return self._side ** 2

    def perimeter(self) -> float:
        return 4 * self._side

    def __repr__(self) -> str:
        return f"Square({self._side})"


# ─── Another LSP violation: Bird hierarchy ────────────────────────────────────

class BadBird:
    def fly(self) -> str:
        return "I'm flying!"


class BadPenguin(BadBird):
    def fly(self) -> str:
        raise NotImplementedError("Penguins can't fly!")  # LSP VIOLATION


def make_bird_fly(bird: BadBird) -> None:
    print(bird.fly())  # crashes for Penguin


# FIX: Segregate the interface
class Bird(ABC):
    @abstractmethod
    def move(self) -> str: ...

    @abstractmethod
    def eat(self) -> str: ...


class FlyingBird(Bird, ABC):
    @abstractmethod
    def fly(self) -> str: ...

    def move(self) -> str:
        return self.fly()


class Sparrow(FlyingBird):
    def fly(self) -> str:
        return "Sparrow flaps wings and flies"

    def eat(self) -> str:
        return "Sparrow eats seeds"


class Eagle(FlyingBird):
    def fly(self) -> str:
        return "Eagle soars on thermals"

    def eat(self) -> str:
        return "Eagle hunts prey"


class Penguin(Bird):
    def move(self) -> str:
        return "Penguin waddles and swims"

    def eat(self) -> str:
        return "Penguin eats fish"


# ─── LSP with preconditions/postconditions ────────────────────────────────────

class PaymentGateway(ABC):
    """Contract:
    - precondition: amount > 0
    - postcondition: returns transaction_id (non-empty string)
    """

    @abstractmethod
    def charge(self, amount: float) -> str:
        """Charge amount. Returns transaction ID."""
        ...


class StripeGateway(PaymentGateway):
    """Weakens precondition (accepts any positive float) — OK per LSP."""

    def charge(self, amount: float) -> str:
        if amount <= 0:
            raise ValueError("Amount must be positive")
        return f"stripe_{amount:.2f}"


class PayPalGateway(PaymentGateway):
    """Strengthens postcondition (guarantees longer ID) — OK per LSP."""

    def charge(self, amount: float) -> str:
        if amount <= 0:
            raise ValueError("Amount must be positive")
        return f"paypal_txn_{amount:.2f}_confirmed"


class BrokenGateway(PaymentGateway):
    """VIOLATES LSP: strengthens precondition (min $10) — callers expecting
    PaymentGateway can pass $5 and it breaks."""

    def charge(self, amount: float) -> str:
        if amount < 10:  # more restrictive than base contract!
            raise ValueError("Minimum charge is $10")
        return f"broken_{amount:.2f}"


def process_payment(gateway: PaymentGateway, amount: float) -> None:
    try:
        txn_id = gateway.charge(amount)
        print(f"  Charged ${amount:.2f} → txn: {txn_id}")
    except ValueError as e:
        print(f"  Failed: {e}")


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== LSP Violation: Rectangle/Square ===")
    test_rectangle_contract(BadRectangle(3, 4))
    test_rectangle_contract(BadSquare(3))  # FAILS

    print("\n=== LSP Fix: Rectangle and Square as siblings ===")
    shapes: list[Shape] = [Rectangle(5, 10), Square(5)]
    for shape in shapes:
        print(f"{shape}: area={shape.area()}, perimeter={shape.perimeter()}")

    print("\n=== LSP Violation: Bird/Penguin ===")
    birds = [BadBird(), BadPenguin()]
    for bird in birds:
        try:
            make_bird_fly(bird)
        except NotImplementedError as e:
            print(f"  Crash: {e}")

    print("\n=== LSP Fix: Segregated Bird hierarchy ===")
    all_birds: list[Bird] = [Sparrow(), Eagle(), Penguin()]
    for bird in all_birds:
        print(f"  {bird.__class__.__name__}: moves={bird.move()}, eats={bird.eat()}")

    print("\n=== LSP Preconditions/Postconditions ===")
    gateways: list[PaymentGateway] = [StripeGateway(), PayPalGateway(), BrokenGateway()]
    for gw in gateways:
        print(f"\n{gw.__class__.__name__}:")
        process_payment(gw, 5.00)   # small amount
        process_payment(gw, 50.00)  # large amount
