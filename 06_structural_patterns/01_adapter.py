"""
Adapter Pattern
Converts one interface to another that clients expect.

Two forms:
  Object Adapter  — wraps via composition (preferred)
  Class Adapter   — wraps via inheritance (less common)
"""

from abc import ABC, abstractmethod
from typing import Any


# ─── Target interface (what our system expects) ───────────────────────────────

class PaymentGateway(ABC):
    """Our system's expected interface for payment processing."""

    @abstractmethod
    def charge(self, amount_cents: int, currency: str, description: str) -> dict:
        """Returns {'transaction_id': str, 'status': str}"""
        ...

    @abstractmethod
    def refund(self, transaction_id: str, amount_cents: int) -> bool: ...


# ─── Adaptees: third-party libraries with different interfaces ────────────────

class StripeSDK:
    """Stripe's actual API — different interface."""

    def create_charge(
        self,
        amount: int,   # Stripe uses cents
        currency: str,
        description: str,
        source: str = "tok_visa",
    ) -> dict:
        print(f"[Stripe] Charging {amount} {currency.upper()} cents")
        return {
            "id": "ch_stripe_123",
            "status": "succeeded",
            "amount": amount,
        }

    def create_refund(self, charge_id: str, amount: int | None = None) -> dict:
        print(f"[Stripe] Refunding charge {charge_id}")
        return {"id": "re_123", "status": "succeeded"}


class PayPalSDK:
    """PayPal's actual API — completely different interface."""

    def execute_payment(
        self,
        value: str,      # PayPal uses string like "12.50"
        currency_code: str,
        intent: str = "sale",
    ) -> str:
        print(f"[PayPal] Payment of {value} {currency_code}")
        return "PAY-paypal-abc123"  # returns payment_id as string

    def issue_refund(self, payment_id: str, refund_amount: str) -> bool:
        print(f"[PayPal] Refund {refund_amount} for payment {payment_id}")
        return True


class SquareSDK:
    """Square's API."""

    def payments_create(self, body: dict) -> dict:
        amount = body.get("amount_money", {}).get("amount", 0)
        currency = body.get("amount_money", {}).get("currency", "USD")
        print(f"[Square] Creating payment: {amount} {currency}")
        return {
            "payment": {
                "id": "sq_pay_xyz",
                "status": "COMPLETED",
            }
        }

    def refunds_create(self, body: dict) -> dict:
        print(f"[Square] Creating refund: {body}")
        return {"refund": {"status": "COMPLETED"}}


# ─── Object Adapters ──────────────────────────────────────────────────────────

class StripeAdapter(PaymentGateway):
    """Adapts StripeSDK to our PaymentGateway interface."""

    def __init__(self, stripe: StripeSDK):
        self._stripe = stripe

    def charge(self, amount_cents: int, currency: str, description: str) -> dict:
        result = self._stripe.create_charge(
            amount=amount_cents,
            currency=currency,
            description=description,
        )
        return {
            "transaction_id": result["id"],
            "status": "success" if result["status"] == "succeeded" else "failed",
        }

    def refund(self, transaction_id: str, amount_cents: int) -> bool:
        result = self._stripe.create_refund(transaction_id, amount_cents)
        return result["status"] == "succeeded"


class PayPalAdapter(PaymentGateway):
    """Adapts PayPalSDK to our PaymentGateway interface."""

    def __init__(self, paypal: PayPalSDK):
        self._paypal = paypal
        self._payment_map: dict[str, str] = {}

    def charge(self, amount_cents: int, currency: str, description: str) -> dict:
        # PayPal takes dollars as string, not cents
        amount_str = f"{amount_cents / 100:.2f}"
        payment_id = self._paypal.execute_payment(amount_str, currency.upper())
        self._payment_map[payment_id] = payment_id
        return {"transaction_id": payment_id, "status": "success"}

    def refund(self, transaction_id: str, amount_cents: int) -> bool:
        amount_str = f"{amount_cents / 100:.2f}"
        return self._paypal.issue_refund(transaction_id, amount_str)


class SquareAdapter(PaymentGateway):
    """Adapts SquareSDK to our PaymentGateway interface."""

    def __init__(self, square: SquareSDK):
        self._square = square

    def charge(self, amount_cents: int, currency: str, description: str) -> dict:
        result = self._square.payments_create({
            "amount_money": {"amount": amount_cents, "currency": currency.upper()},
            "note": description,
            "idempotency_key": f"key_{amount_cents}",
        })
        payment = result["payment"]
        return {
            "transaction_id": payment["id"],
            "status": "success" if payment["status"] == "COMPLETED" else "failed",
        }

    def refund(self, transaction_id: str, amount_cents: int) -> bool:
        result = self._square.refunds_create({
            "payment_id": transaction_id,
            "amount_money": {"amount": amount_cents, "currency": "USD"},
        })
        return result["refund"]["status"] == "COMPLETED"


# ─── Client code — works with any PaymentGateway ─────────────────────────────

class OrderProcessor:
    def __init__(self, gateway: PaymentGateway):
        self._gateway = gateway

    def checkout(self, item: str, price_cents: int) -> str:
        print(f"Checking out: {item} for ${price_cents / 100:.2f}")
        result = self._gateway.charge(price_cents, "USD", f"Purchase: {item}")
        if result["status"] != "success":
            raise RuntimeError("Payment failed")
        print(f"  → Transaction: {result['transaction_id']}")
        return result["transaction_id"]

    def cancel_order(self, txn_id: str, amount_cents: int) -> None:
        success = self._gateway.refund(txn_id, amount_cents)
        if success:
            print(f"  → Refund processed for {txn_id}")
        else:
            print(f"  → Refund FAILED for {txn_id}")


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Adapter: Stripe ===")
    processor = OrderProcessor(StripeAdapter(StripeSDK()))
    txn = processor.checkout("Laptop", 99999)
    processor.cancel_order(txn, 99999)

    print("\n=== Adapter: PayPal ===")
    processor = OrderProcessor(PayPalAdapter(PayPalSDK()))
    txn = processor.checkout("Phone", 59999)
    processor.cancel_order(txn, 59999)

    print("\n=== Adapter: Square ===")
    processor = OrderProcessor(SquareAdapter(SquareSDK()))
    txn = processor.checkout("Headphones", 14999)
    processor.cancel_order(txn, 14999)
