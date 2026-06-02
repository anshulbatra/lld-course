"""
Facade Pattern
Provides a simplified interface to a complex subsystem.

The facade doesn't add functionality — it simplifies the API.
It can also decouple clients from the subsystem internals.
"""

from dataclasses import dataclass, field
from typing import Optional


# ─── Complex Subsystem: Home Theater ─────────────────────────────────────────

class Amplifier:
    def __init__(self, name: str):
        self.name = name

    def on(self) -> None:
        print(f"  [{self.name}] Power ON")

    def off(self) -> None:
        print(f"  [{self.name}] Power OFF")

    def set_volume(self, level: int) -> None:
        print(f"  [{self.name}] Volume → {level}")

    def set_input(self, source: str) -> None:
        print(f"  [{self.name}] Input → {source}")


class DVDPlayer:
    def on(self) -> None:
        print("  [DVD] Power ON")

    def off(self) -> None:
        print("  [DVD] Power OFF")

    def play(self, movie: str) -> None:
        print(f"  [DVD] Playing: {movie}")

    def stop(self) -> None:
        print("  [DVD] Stop")

    def eject(self) -> None:
        print("  [DVD] Ejecting disc")


class Projector:
    def on(self) -> None:
        print("  [Projector] Power ON")

    def off(self) -> None:
        print("  [Projector] Power OFF")

    def wide_screen_mode(self) -> None:
        print("  [Projector] Widescreen 16:9")

    def tv_mode(self) -> None:
        print("  [Projector] TV mode 4:3")


class TheaterLights:
    def dim(self, level: int) -> None:
        print(f"  [Lights] Dimming to {level}%")

    def on(self) -> None:
        print("  [Lights] Full brightness")


class Screen:
    def up(self) -> None:
        print("  [Screen] Retracting")

    def down(self) -> None:
        print("  [Screen] Lowering")


class PopcornMaker:
    def on(self) -> None:
        print("  [Popcorn] Starting")

    def off(self) -> None:
        print("  [Popcorn] Stopping")

    def pop(self) -> None:
        print("  [Popcorn] Popping!")


# ─── Facade ───────────────────────────────────────────────────────────────────

class HomeTheaterFacade:
    """Client needs to call 10+ steps to watch a movie. Facade wraps it all."""

    def __init__(
        self,
        amp: Amplifier,
        dvd: DVDPlayer,
        projector: Projector,
        lights: TheaterLights,
        screen: Screen,
        popcorn: PopcornMaker,
    ):
        self._amp = amp
        self._dvd = dvd
        self._projector = projector
        self._lights = lights
        self._screen = screen
        self._popcorn = popcorn

    def watch_movie(self, movie: str) -> None:
        print(f"\n--- Preparing to watch: {movie} ---")
        self._popcorn.on()
        self._popcorn.pop()
        self._lights.dim(10)
        self._screen.down()
        self._projector.on()
        self._projector.wide_screen_mode()
        self._amp.on()
        self._amp.set_input("DVD")
        self._amp.set_volume(5)
        self._dvd.on()
        self._dvd.play(movie)
        print("--- Enjoy! ---")

    def end_movie(self) -> None:
        print("\n--- Shutting down home theater ---")
        self._popcorn.off()
        self._lights.on()
        self._screen.up()
        self._projector.off()
        self._amp.off()
        self._dvd.stop()
        self._dvd.off()


# ─── Real-world Facade: E-Commerce Order Facade ───────────────────────────────

class InventoryService:
    def reserve(self, product_id: str, qty: int) -> bool:
        print(f"  [Inventory] Reserving {qty} of {product_id}")
        return True

    def release(self, product_id: str, qty: int) -> None:
        print(f"  [Inventory] Releasing {qty} of {product_id}")


class PaymentService:
    def charge(self, user_id: str, amount: float) -> Optional[str]:
        print(f"  [Payment] Charging ${amount:.2f} from user {user_id}")
        return "txn_12345"

    def refund(self, txn_id: str) -> bool:
        print(f"  [Payment] Refunding transaction {txn_id}")
        return True


class ShippingService:
    def create_shipment(self, order_id: str, address: str) -> str:
        print(f"  [Shipping] Creating shipment for order {order_id} → {address}")
        return f"SHIP_{order_id}"

    def cancel_shipment(self, shipment_id: str) -> None:
        print(f"  [Shipping] Cancelling shipment {shipment_id}")


class NotificationService:
    def send_confirmation(self, user_id: str, order_id: str) -> None:
        print(f"  [Notify] Confirmation sent to user {user_id} for order {order_id}")

    def send_cancellation(self, user_id: str, order_id: str) -> None:
        print(f"  [Notify] Cancellation sent to user {user_id} for order {order_id}")


@dataclass
class OrderResult:
    success: bool
    order_id: Optional[str] = None
    transaction_id: Optional[str] = None
    shipment_id: Optional[str] = None
    error: Optional[str] = None


class OrderFacade:
    """
    Hides the complexity of coordinating inventory, payment, shipping, and notifications.
    Client calls one method — facade handles everything.
    """

    def __init__(
        self,
        inventory: InventoryService,
        payment: PaymentService,
        shipping: ShippingService,
        notifications: NotificationService,
    ):
        self._inventory = inventory
        self._payment = payment
        self._shipping = shipping
        self._notifications = notifications
        self._order_counter = 0

    def place_order(
        self,
        user_id: str,
        product_id: str,
        qty: int,
        amount: float,
        address: str,
    ) -> OrderResult:
        print(f"\n--- Placing order for user {user_id} ---")
        self._order_counter += 1
        order_id = f"ORD-{self._order_counter:04d}"

        if not self._inventory.reserve(product_id, qty):
            return OrderResult(success=False, error="Out of stock")

        txn_id = self._payment.charge(user_id, amount)
        if not txn_id:
            self._inventory.release(product_id, qty)
            return OrderResult(success=False, error="Payment failed")

        shipment_id = self._shipping.create_shipment(order_id, address)
        self._notifications.send_confirmation(user_id, order_id)

        return OrderResult(
            success=True,
            order_id=order_id,
            transaction_id=txn_id,
            shipment_id=shipment_id,
        )

    def cancel_order(self, result: OrderResult, user_id: str) -> bool:
        print(f"\n--- Cancelling order {result.order_id} ---")
        if result.shipment_id:
            self._shipping.cancel_shipment(result.shipment_id)
        if result.transaction_id:
            self._payment.refund(result.transaction_id)
        self._notifications.send_cancellation(user_id, result.order_id)
        return True


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Home Theater Facade ===")
    amp = Amplifier("Denon AVR")
    theater = HomeTheaterFacade(
        amp=amp,
        dvd=DVDPlayer(),
        projector=Projector(),
        lights=TheaterLights(),
        screen=Screen(),
        popcorn=PopcornMaker(),
    )
    theater.watch_movie("Inception")
    theater.end_movie()

    print("\n=== E-Commerce Order Facade ===")
    order_facade = OrderFacade(
        inventory=InventoryService(),
        payment=PaymentService(),
        shipping=ShippingService(),
        notifications=NotificationService(),
    )

    result = order_facade.place_order(
        user_id="u42",
        product_id="LAPTOP-PRO",
        qty=1,
        amount=999.99,
        address="123 Main St, New York",
    )
    print(f"\nOrder result: {result}")

    order_facade.cancel_order(result, "u42")
