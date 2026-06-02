"""
Inheritance — a child class acquires attributes and methods from a parent class.

Types covered:
  1. Single inheritance
  2. Multi-level inheritance
  3. Multiple inheritance + MRO (Method Resolution Order)
  4. Mixin pattern
  5. When NOT to use inheritance (prefer composition)
"""

from abc import ABC, abstractmethod


# ─── 1. Single Inheritance ────────────────────────────────────────────────────

class Vehicle:
    def __init__(self, make: str, model: str, year: int):
        self.make = make
        self.model = model
        self.year = year
        self._speed = 0

    def accelerate(self, amount: int) -> None:
        self._speed += amount
        print(f"{self.model} accelerates to {self._speed} km/h")

    def brake(self, amount: int) -> None:
        self._speed = max(0, self._speed - amount)
        print(f"{self.model} brakes to {self._speed} km/h")

    def __repr__(self) -> str:
        return f"{self.year} {self.make} {self.model}"


class Car(Vehicle):
    def __init__(self, make: str, model: str, year: int, num_doors: int):
        super().__init__(make, model, year)  # ALWAYS call super().__init__
        self.num_doors = num_doors

    def honk(self) -> None:
        print(f"{self.model} goes beep!")

    def __repr__(self) -> str:
        return f"{super().__repr__()} ({self.num_doors}-door)"


class Truck(Vehicle):
    def __init__(self, make: str, model: str, year: int, payload_tons: float):
        super().__init__(make, model, year)
        self.payload_tons = payload_tons

    def load_cargo(self, tons: float) -> None:
        if tons > self.payload_tons:
            raise ValueError(f"Exceeds payload capacity of {self.payload_tons}t")
        print(f"Loaded {tons}t onto {self.model}")


# ─── 2. Multi-level Inheritance ───────────────────────────────────────────────

class Animal:
    def __init__(self, name: str):
        self.name = name

    def breathe(self) -> str:
        return f"{self.name} breathes"


class Mammal(Animal):
    def __init__(self, name: str, fur_color: str):
        super().__init__(name)
        self.fur_color = fur_color

    def feed_young(self) -> str:
        return f"{self.name} feeds its young with milk"


class Dog(Mammal):
    def __init__(self, name: str, fur_color: str, breed: str):
        super().__init__(name, fur_color)
        self.breed = breed

    def speak(self) -> str:
        return f"{self.name} says: Woof!"

    def fetch(self, item: str) -> str:
        return f"{self.name} fetches the {item}"


# ─── 3. Multiple Inheritance + MRO ────────────────────────────────────────────

class Flyable:
    def fly(self) -> str:
        return "Flying..."


class Swimmable:
    def swim(self) -> str:
        return "Swimming..."


class Duck(Animal, Flyable, Swimmable):
    """Duck can fly AND swim. Python uses C3 linearization for MRO."""

    def __init__(self, name: str):
        super().__init__(name)  # calls Animal.__init__ via MRO

    def quack(self) -> str:
        return f"{self.name} says: Quack!"


# ─── 4. Mixin Pattern (the right way to use multiple inheritance) ─────────────
# Mixins add behavior without being standalone classes.
# Convention: name them with "Mixin" suffix.

class LogMixin:
    """Adds logging capability to any class."""

    def log(self, message: str) -> None:
        print(f"[{self.__class__.__name__}] {message}")


class SerializeMixin:
    """Adds JSON-like serialization to any class."""

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if not k.startswith('_')}


class User(LogMixin, SerializeMixin):
    def __init__(self, user_id: int, name: str, email: str):
        self.user_id = user_id
        self.name = name
        self.email = email

    def update_email(self, new_email: str) -> None:
        old = self.email
        self.email = new_email
        self.log(f"Email changed from {old} to {new_email}")


# ─── 5. Composition vs Inheritance ───────────────────────────────────────────
# BAD: using inheritance for HAS-A relationship

class BadEngine:
    def start(self): print("Engine starting")
    def stop(self): print("Engine stopping")

class BadCar(BadEngine):  # Car IS-A Engine? WRONG!
    pass


# GOOD: composition

class Engine:
    def __init__(self, horsepower: int):
        self.horsepower = horsepower
        self._running = False

    def start(self) -> None:
        self._running = True
        print(f"{self.horsepower}hp engine started")

    def stop(self) -> None:
        self._running = False
        print("Engine stopped")

    @property
    def is_running(self) -> bool:
        return self._running


class GoodCar:
    """Car HAS-A Engine — correct use of composition."""

    def __init__(self, make: str, engine: Engine):
        self.make = make
        self._engine = engine  # composed, not inherited

    def start(self) -> None:
        print(f"Starting {self.make}...")
        self._engine.start()

    def stop(self) -> None:
        self._engine.stop()


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Single Inheritance ===")
    car = Car("Toyota", "Camry", 2023, 4)
    print(car)
    car.accelerate(60)
    car.honk()

    print("\n=== Multi-level Inheritance ===")
    dog = Dog("Rex", "brown", "Labrador")
    print(dog.breathe())       # from Animal
    print(dog.feed_young())    # from Mammal
    print(dog.speak())         # from Dog
    print(dog.fetch("ball"))

    print("\n=== Multiple Inheritance + MRO ===")
    duck = Duck("Donald")
    print(duck.fly())
    print(duck.swim())
    print(duck.quack())
    print(f"MRO: {[c.__name__ for c in Duck.__mro__]}")

    print("\n=== Mixin Pattern ===")
    user = User(1, "Alice", "alice@example.com")
    user.update_email("alice@newdomain.com")
    print(user.to_dict())

    print("\n=== Composition (correct) ===")
    engine = Engine(200)
    good_car = GoodCar("Honda", engine)
    good_car.start()
    good_car.stop()
