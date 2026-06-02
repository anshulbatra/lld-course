"""
State Pattern
Allow an object to alter its behavior when its internal state changes.
The object will appear to change its class.

Instead of giant if/elif on state, each state is a class.
"""

from abc import ABC, abstractmethod
from enum import Enum, auto


# ─── Vending Machine State Pattern ───────────────────────────────────────────

class VendingMachineState(ABC):
    """Each state handles events differently."""

    @abstractmethod
    def insert_coin(self, machine: "VendingMachine", amount: float) -> None: ...

    @abstractmethod
    def select_product(self, machine: "VendingMachine", product_id: str) -> None: ...

    @abstractmethod
    def dispense(self, machine: "VendingMachine") -> None: ...

    @abstractmethod
    def cancel(self, machine: "VendingMachine") -> None: ...

    @property
    @abstractmethod
    def name(self) -> str: ...


class IdleState(VendingMachineState):
    @property
    def name(self) -> str:
        return "IDLE"

    def insert_coin(self, machine: "VendingMachine", amount: float) -> None:
        machine.add_credit(amount)
        print(f"  Coin inserted: ${amount:.2f}. Credit: ${machine.credit:.2f}")
        machine.set_state(machine.has_credit_state)

    def select_product(self, machine: "VendingMachine", product_id: str) -> None:
        print("  Please insert a coin first.")

    def dispense(self, machine: "VendingMachine") -> None:
        print("  No product selected.")

    def cancel(self, machine: "VendingMachine") -> None:
        print("  Nothing to cancel.")


class HasCreditState(VendingMachineState):
    @property
    def name(self) -> str:
        return "HAS_CREDIT"

    def insert_coin(self, machine: "VendingMachine", amount: float) -> None:
        machine.add_credit(amount)
        print(f"  Additional coin: ${amount:.2f}. Total credit: ${machine.credit:.2f}")

    def select_product(self, machine: "VendingMachine", product_id: str) -> None:
        product = machine.get_product(product_id)
        if product is None:
            print(f"  Product {product_id} not found.")
            return
        name, price = product
        if machine.credit < price:
            print(f"  Insufficient credit. Need ${price:.2f}, have ${machine.credit:.2f}")
            return
        machine.select(product_id)
        print(f"  Selected: {name} (${price:.2f})")
        machine.set_state(machine.product_selected_state)

    def dispense(self, machine: "VendingMachine") -> None:
        print("  Select a product first.")

    def cancel(self, machine: "VendingMachine") -> None:
        refund = machine.credit
        machine.clear_credit()
        print(f"  Cancelled. Refunded: ${refund:.2f}")
        machine.set_state(machine.idle_state)


class ProductSelectedState(VendingMachineState):
    @property
    def name(self) -> str:
        return "PRODUCT_SELECTED"

    def insert_coin(self, machine: "VendingMachine", amount: float) -> None:
        print("  Product already selected. Please collect or cancel.")

    def select_product(self, machine: "VendingMachine", product_id: str) -> None:
        print("  Already selected. Press dispense.")

    def dispense(self, machine: "VendingMachine") -> None:
        product_id = machine.selected_product
        product = machine.get_product(product_id)
        name, price = product
        change = machine.credit - price
        machine.deduct_credit(price)
        machine.remove_product(product_id)
        print(f"  Dispensing: {name}")
        if change > 0:
            print(f"  Change returned: ${change:.2f}")
        machine.clear_credit()
        machine.deselect()
        if machine.is_empty():
            machine.set_state(machine.out_of_stock_state)
        else:
            machine.set_state(machine.idle_state)

    def cancel(self, machine: "VendingMachine") -> None:
        refund = machine.credit
        machine.clear_credit()
        machine.deselect()
        print(f"  Cancelled. Refunded: ${refund:.2f}")
        machine.set_state(machine.idle_state)


class OutOfStockState(VendingMachineState):
    @property
    def name(self) -> str:
        return "OUT_OF_STOCK"

    def insert_coin(self, machine: "VendingMachine", amount: float) -> None:
        print("  Machine is out of stock. Coin returned.")

    def select_product(self, machine: "VendingMachine", product_id: str) -> None:
        print("  Machine is out of stock.")

    def dispense(self, machine: "VendingMachine") -> None:
        print("  Machine is out of stock.")

    def cancel(self, machine: "VendingMachine") -> None:
        print("  Machine is out of stock.")


class VendingMachine:
    def __init__(self):
        # States
        self.idle_state = IdleState()
        self.has_credit_state = HasCreditState()
        self.product_selected_state = ProductSelectedState()
        self.out_of_stock_state = OutOfStockState()

        self._state: VendingMachineState = self.idle_state
        self._credit: float = 0.0
        self._selected: str = ""
        self._inventory: dict[str, tuple[str, float]] = {
            "A1": ("Cola", 1.50),
            "A2": ("Water", 1.00),
            "B1": ("Chips", 2.00),
        }

    def set_state(self, state: VendingMachineState) -> None:
        print(f"  [State: {self._state.name} → {state.name}]")
        self._state = state

    def insert_coin(self, amount: float) -> None:
        self._state.insert_coin(self, amount)

    def select_product(self, product_id: str) -> None:
        self._state.select_product(self, product_id)

    def dispense(self) -> None:
        self._state.dispense(self)

    def cancel(self) -> None:
        self._state.cancel(self)

    def add_credit(self, amount: float) -> None:
        self._credit += amount

    def deduct_credit(self, amount: float) -> None:
        self._credit -= amount

    def clear_credit(self) -> None:
        self._credit = 0.0

    def select(self, product_id: str) -> None:
        self._selected = product_id

    def deselect(self) -> None:
        self._selected = ""

    def get_product(self, product_id: str):
        return self._inventory.get(product_id)

    def remove_product(self, product_id: str) -> None:
        del self._inventory[product_id]

    def is_empty(self) -> bool:
        return len(self._inventory) == 0

    @property
    def credit(self) -> float:
        return self._credit

    @property
    def selected_product(self) -> str:
        return self._selected

    @property
    def current_state(self) -> str:
        return self._state.name


# ─── Traffic Light State Machine ─────────────────────────────────────────────

class TrafficLightState(ABC):
    @abstractmethod
    def next_state(self) -> "TrafficLightState": ...

    @abstractmethod
    def display(self) -> None: ...

    @property
    @abstractmethod
    def duration_seconds(self) -> int: ...


class RedLight(TrafficLightState):
    def next_state(self) -> TrafficLightState:
        return GreenLight()

    def display(self) -> None:
        print("  🔴 STOP")

    @property
    def duration_seconds(self) -> int:
        return 30


class GreenLight(TrafficLightState):
    def next_state(self) -> TrafficLightState:
        return YellowLight()

    def display(self) -> None:
        print("  🟢 GO")

    @property
    def duration_seconds(self) -> int:
        return 25


class YellowLight(TrafficLightState):
    def next_state(self) -> TrafficLightState:
        return RedLight()

    def display(self) -> None:
        print("  🟡 CAUTION")

    @property
    def duration_seconds(self) -> int:
        return 5


class TrafficLight:
    def __init__(self):
        self._state: TrafficLightState = RedLight()

    def cycle(self) -> None:
        self._state.display()
        self._state = self._state.next_state()


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== State: Vending Machine ===")
    vm = VendingMachine()
    print(f"State: {vm.current_state}")

    print("\n--- Successful purchase ---")
    vm.insert_coin(1.00)
    vm.insert_coin(0.50)
    vm.select_product("A1")   # Cola $1.50
    vm.dispense()

    print(f"\nState after purchase: {vm.current_state}")

    print("\n--- Cancel flow ---")
    vm.insert_coin(2.00)
    vm.select_product("B1")   # Chips $2.00
    vm.cancel()
    print(f"State after cancel: {vm.current_state}")

    print("\n--- Insufficient credit ---")
    vm.insert_coin(0.50)
    vm.select_product("B1")   # needs $2.00, only have $0.50
    vm.insert_coin(1.00)
    vm.insert_coin(0.50)
    vm.select_product("B1")
    vm.dispense()

    print("\n=== State: Traffic Light ===")
    light = TrafficLight()
    for _ in range(6):
        light.cycle()
