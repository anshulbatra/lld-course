"""
Vending Machine — Complete LLD Solution

The State pattern is the star here. Each state handles actions differently.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Optional


# ─── Coin ─────────────────────────────────────────────────────────────────────

class Coin(Enum):
    QUARTER = 0.25
    HALF = 0.50
    ONE = 1.00
    TWO = 2.00


# ─── Product ──────────────────────────────────────────────────────────────────

@dataclass
class Product:
    product_id: str
    name: str
    price: float
    quantity: int

    def is_available(self) -> bool:
        return self.quantity > 0

    def dispense(self) -> None:
        if self.quantity <= 0:
            raise RuntimeError(f"'{self.name}' out of stock")
        self.quantity -= 1

    def __repr__(self) -> str:
        return f"Product({self.product_id}, {self.name!r}, ${self.price:.2f}, qty={self.quantity})"


# ─── State Interface ──────────────────────────────────────────────────────────

class VMState(ABC):
    @abstractmethod
    def insert_coin(self, vm: "VendingMachine", coin: Coin) -> None: ...

    @abstractmethod
    def select_product(self, vm: "VendingMachine", product_id: str) -> None: ...

    @abstractmethod
    def cancel(self, vm: "VendingMachine") -> None: ...

    @property
    @abstractmethod
    def name(self) -> str: ...


# ─── Concrete States ──────────────────────────────────────────────────────────

class IdleState(VMState):
    @property
    def name(self) -> str:
        return "IDLE"

    def insert_coin(self, vm: "VendingMachine", coin: Coin) -> None:
        vm.add_credit(coin.value)
        print(f"  Inserted ${coin.value:.2f}. Credit: ${vm.credit:.2f}")
        vm.transition_to(vm.has_credit_state)

    def select_product(self, vm: "VendingMachine", product_id: str) -> None:
        print("  Please insert a coin first.")

    def cancel(self, vm: "VendingMachine") -> None:
        print("  Nothing to cancel.")


class HasCreditState(VMState):
    @property
    def name(self) -> str:
        return "HAS_CREDIT"

    def insert_coin(self, vm: "VendingMachine", coin: Coin) -> None:
        vm.add_credit(coin.value)
        print(f"  Inserted ${coin.value:.2f}. Total: ${vm.credit:.2f}")

    def select_product(self, vm: "VendingMachine", product_id: str) -> None:
        product = vm.get_product(product_id)
        if not product:
            print(f"  Product '{product_id}' not found.")
            return
        if not product.is_available():
            print(f"  '{product.name}' is out of stock.")
            return
        if vm.credit < product.price:
            print(f"  Insufficient credit. Need ${product.price:.2f}, have ${vm.credit:.2f}")
            return
        vm.set_selected(product_id)
        print(f"  Selected: {product.name} (${product.price:.2f})")
        vm.transition_to(vm.product_selected_state)

    def cancel(self, vm: "VendingMachine") -> None:
        refund = vm.credit
        vm.clear_credit()
        print(f"  Cancelled. Refunded: ${refund:.2f}")
        vm.transition_to(vm.idle_state)


class ProductSelectedState(VMState):
    @property
    def name(self) -> str:
        return "PRODUCT_SELECTED"

    def insert_coin(self, vm: "VendingMachine", coin: Coin) -> None:
        print("  Product already selected. Press dispense or cancel.")

    def select_product(self, vm: "VendingMachine", product_id: str) -> None:
        # Allow re-selection
        product = vm.get_product(product_id)
        if not product or not product.is_available():
            print(f"  Cannot select '{product_id}'. Keeping current selection.")
            return
        if vm.credit < product.price:
            print(f"  Insufficient credit for '{product.name}'.")
            return
        vm.set_selected(product_id)
        print(f"  Changed selection to: {product.name}")

    def cancel(self, vm: "VendingMachine") -> None:
        refund = vm.credit
        vm.clear_credit()
        vm.set_selected(None)
        print(f"  Cancelled. Refunded: ${refund:.2f}")
        vm.transition_to(vm.idle_state)


class OutOfStockState(VMState):
    @property
    def name(self) -> str:
        return "OUT_OF_STOCK"

    def insert_coin(self, vm: "VendingMachine", coin: Coin) -> None:
        print(f"  Machine is out of stock. Returning ${coin.value:.2f}")

    def select_product(self, vm: "VendingMachine", product_id: str) -> None:
        print("  Machine is out of stock. Please wait for restock.")

    def cancel(self, vm: "VendingMachine") -> None:
        print("  Machine is out of stock.")


# ─── Vending Machine ──────────────────────────────────────────────────────────

class VendingMachine:
    _instance: Optional["VendingMachine"] = None

    def __new__(cls) -> "VendingMachine":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):
            self._initialized = True
            # States
            self.idle_state = IdleState()
            self.has_credit_state = HasCreditState()
            self.product_selected_state = ProductSelectedState()
            self.out_of_stock_state = OutOfStockState()

            self._state: VMState = self.idle_state
            self._credit: float = 0.0
            self._selected_id: Optional[str] = None
            self._products: dict[str, Product] = {}

    @classmethod
    def reset(cls) -> None:
        cls._instance = None

    def transition_to(self, state: VMState) -> None:
        print(f"  [State: {self._state.name} → {state.name}]")
        self._state = state

    # Public API — delegates to current state
    def insert_coin(self, coin: Coin) -> None:
        self._state.insert_coin(self, coin)

    def select_product(self, product_id: str) -> None:
        self._state.select_product(self, product_id)

    def dispense(self) -> Optional[Product]:
        """Only works when in ProductSelectedState."""
        if not isinstance(self._state, ProductSelectedState):
            print(f"  Cannot dispense in state: {self._state.name}")
            return None

        product = self._products.get(self._selected_id)
        change = self._credit - product.price
        product.dispense()

        self.clear_credit()
        self.set_selected(None)

        print(f"  Dispensing: {product.name}!")
        if change > 0.001:
            print(f"  Change returned: ${change:.2f}")

        if self._all_out_of_stock():
            self.transition_to(self.out_of_stock_state)
        else:
            self.transition_to(self.idle_state)

        return product

    def cancel(self) -> None:
        self._state.cancel(self)

    def restock(self, product_id: str, quantity: int) -> None:
        if product_id in self._products:
            self._products[product_id].quantity += quantity
            print(f"  Restocked '{self._products[product_id].name}' (+{quantity})")
            if isinstance(self._state, OutOfStockState):
                self.transition_to(self.idle_state)
        else:
            print(f"  Product '{product_id}' not in inventory.")

    def add_product(self, product: Product) -> None:
        self._products[product.product_id] = product

    # Internal helpers (called by states)
    def add_credit(self, amount: float) -> None:
        self._credit += amount

    def clear_credit(self) -> None:
        self._credit = 0.0

    def set_selected(self, product_id: Optional[str]) -> None:
        self._selected_id = product_id

    def get_product(self, product_id: str) -> Optional[Product]:
        return self._products.get(product_id)

    def _all_out_of_stock(self) -> bool:
        return all(not p.is_available() for p in self._products.values())

    @property
    def credit(self) -> float:
        return self._credit

    @property
    def current_state(self) -> str:
        return self._state.name

    def display_products(self) -> None:
        print("  Available products:")
        for p in self._products.values():
            status = "✓" if p.is_available() else "✗"
            print(f"    [{status}] {p.product_id}: {p.name} ${p.price:.2f} (qty: {p.quantity})")


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    VendingMachine.reset()
    vm = VendingMachine()

    # Stock the machine
    vm.add_product(Product("A1", "Cola",   1.50, 2))
    vm.add_product(Product("A2", "Water",  1.00, 1))
    vm.add_product(Product("B1", "Chips",  2.00, 1))
    vm.add_product(Product("B2", "Candy",  0.75, 3))

    print("=== Product Display ===")
    vm.display_products()

    print("\n=== Scenario 1: Successful purchase with change ===")
    vm.insert_coin(Coin.ONE)
    vm.insert_coin(Coin.ONE)
    vm.select_product("A1")   # Cola $1.50
    vm.dispense()

    print(f"\nState: {vm.current_state}")

    print("\n=== Scenario 2: Insufficient credit ===")
    vm.insert_coin(Coin.QUARTER)
    vm.select_product("B1")   # Chips $2.00, only $0.25 credit
    vm.cancel()

    print("\n=== Scenario 3: Cancel after selection ===")
    vm.insert_coin(Coin.TWO)
    vm.select_product("B2")   # Candy $0.75
    vm.cancel()

    print("\n=== Scenario 4: Out of stock ===")
    vm.insert_coin(Coin.ONE)
    vm.select_product("A2")   # Water - 1 copy
    vm.dispense()
    # Now water is out

    print("\n=== Final product display ===")
    vm.display_products()
