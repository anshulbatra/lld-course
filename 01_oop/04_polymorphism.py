"""
Polymorphism — the same interface, different implementations.

Types covered:
  1. Runtime polymorphism (method overriding) — most important for LLD
  2. Duck typing (Python's natural polymorphism)
  3. Operator overloading (__dunder__ methods)
  4. Practical: replacing if/elif chains with polymorphism
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


# ─── 1. Runtime Polymorphism ──────────────────────────────────────────────────

class Notification(ABC):
    @abstractmethod
    def send(self, recipient: str, message: str) -> None:
        ...

    def __repr__(self) -> str:
        return self.__class__.__name__


class EmailNotification(Notification):
    def send(self, recipient: str, message: str) -> None:
        print(f"[EMAIL] To: {recipient} | {message}")


class SMSNotification(Notification):
    def send(self, recipient: str, message: str) -> None:
        print(f"[SMS] To: {recipient} | {message[:160]}")  # SMS limit


class PushNotification(Notification):
    def send(self, recipient: str, message: str) -> None:
        print(f"[PUSH] To: {recipient} device | {message}")


class SlackNotification(Notification):
    def __init__(self, channel: str):
        self.channel = channel

    def send(self, recipient: str, message: str) -> None:
        print(f"[SLACK] #{self.channel} @{recipient}: {message}")


def notify_user(notifier: Notification, user: str, msg: str) -> None:
    """Doesn't care which notifier — polymorphism handles it."""
    notifier.send(user, msg)


# ─── 2. Replacing if/elif with Polymorphism ───────────────────────────────────

# BAD: if/elif chain — violates Open/Closed Principle
def bad_process_payment(payment_type: str, amount: float) -> None:
    if payment_type == "credit_card":
        print(f"Processing ${amount} via credit card")
    elif payment_type == "paypal":
        print(f"Processing ${amount} via PayPal")
    elif payment_type == "crypto":
        print(f"Processing ${amount} via crypto")
    # Adding a new type requires modifying this function!


# GOOD: Polymorphic approach
class PaymentProcessor(ABC):
    @abstractmethod
    def process(self, amount: float) -> None: ...

    @abstractmethod
    def refund(self, amount: float) -> None: ...


class CreditCardProcessor(PaymentProcessor):
    def __init__(self, card_number: str):
        self._card = card_number[-4:]  # store only last 4 digits

    def process(self, amount: float) -> None:
        print(f"Charging ${amount:.2f} to card ending in {self._card}")

    def refund(self, amount: float) -> None:
        print(f"Refunding ${amount:.2f} to card ending in {self._card}")


class PayPalProcessor(PaymentProcessor):
    def __init__(self, email: str):
        self._email = email

    def process(self, amount: float) -> None:
        print(f"Charging ${amount:.2f} to PayPal account {self._email}")

    def refund(self, amount: float) -> None:
        print(f"Refunding ${amount:.2f} to PayPal account {self._email}")


class CryptoProcessor(PaymentProcessor):
    def __init__(self, wallet: str):
        self._wallet = wallet

    def process(self, amount: float) -> None:
        print(f"Transferring ${amount:.2f} in BTC to {self._wallet[:8]}...")

    def refund(self, amount: float) -> None:
        print(f"Crypto refunds are manual — contact support")


def checkout(processor: PaymentProcessor, amount: float) -> None:
    """Adding a new payment type never requires changing this function."""
    processor.process(amount)


# ─── 3. Duck Typing ───────────────────────────────────────────────────────────
# Python doesn't require explicit interface declarations.
# If it walks like a duck and quacks like a duck, it IS a duck.

class FileWriter:
    def write(self, data: str) -> None:
        print(f"Writing to file: {data}")


class DatabaseWriter:
    def write(self, data: str) -> None:
        print(f"Inserting to DB: {data}")


class NetworkWriter:
    def write(self, data: str) -> None:
        print(f"Sending over network: {data}")


def save_data(writer, data: str) -> None:
    """Accepts any object with a write() method — no ABC needed."""
    writer.write(data)


# ─── 4. Operator Overloading ─────────────────────────────────────────────────

@dataclass
class Vector2D:
    x: float
    y: float

    def __add__(self, other: "Vector2D") -> "Vector2D":
        return Vector2D(self.x + other.x, self.y + other.y)

    def __sub__(self, other: "Vector2D") -> "Vector2D":
        return Vector2D(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar: float) -> "Vector2D":
        return Vector2D(self.x * scalar, self.y * scalar)

    def __rmul__(self, scalar: float) -> "Vector2D":
        return self.__mul__(scalar)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Vector2D):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __abs__(self) -> float:
        return (self.x ** 2 + self.y ** 2) ** 0.5

    def __repr__(self) -> str:
        return f"Vector2D({self.x}, {self.y})"


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Runtime Polymorphism ===")
    notifiers: list[Notification] = [
        EmailNotification(),
        SMSNotification(),
        PushNotification(),
        SlackNotification("engineering"),
    ]
    for n in notifiers:
        notify_user(n, "alice", "Your order is ready!")

    print("\n=== Replacing if/elif with Polymorphism ===")
    processors: list[PaymentProcessor] = [
        CreditCardProcessor("4111111111111234"),
        PayPalProcessor("alice@example.com"),
        CryptoProcessor("1A1zP1eP5QGefi2DMPTfTL5SLmv7Divf"),
    ]
    for p in processors:
        checkout(p, 99.99)

    print("\n=== Duck Typing ===")
    writers = [FileWriter(), DatabaseWriter(), NetworkWriter()]
    for w in writers:
        save_data(w, "user_record_42")

    print("\n=== Operator Overloading ===")
    v1 = Vector2D(3, 4)
    v2 = Vector2D(1, 2)
    print(f"v1 = {v1}, |v1| = {abs(v1)}")
    print(f"v1 + v2 = {v1 + v2}")
    print(f"v1 - v2 = {v1 - v2}")
    print(f"v1 * 2 = {v1 * 2}")
    print(f"3 * v2 = {3 * v2}")
