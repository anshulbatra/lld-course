"""
Class Relationships: Association, Aggregation, Composition.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional


# ════════════════════════════════════════════════════════════════════
# ASSOCIATION — "uses" (A references B, but neither owns the other)
# ════════════════════════════════════════════════════════════════════

class Patient:
    def __init__(self, name: str, condition: str):
        self.name = name
        self.condition = condition

    def __repr__(self) -> str:
        return f"Patient({self.name!r}, {self.condition!r})"


class Doctor:
    def __init__(self, name: str, specialty: str):
        self.name = name
        self.specialty = specialty
        self._appointments: list[Patient] = []

    def schedule(self, patient: Patient) -> None:
        """Association: Doctor USES Patient, doesn't own it."""
        self._appointments.append(patient)
        print(f"Dr. {self.name} scheduled {patient.name}")

    def treat(self, patient: Patient) -> None:
        print(f"Dr. {self.name} is treating {patient.name} for {patient.condition}")

    def list_appointments(self) -> list[str]:
        return [p.name for p in self._appointments]


# Bidirectional association (less common, adds coupling)
class Student:
    def __init__(self, name: str):
        self.name = name
        self._courses: list["Course"] = []

    def enroll(self, course: "Course") -> None:
        if course not in self._courses:
            self._courses.append(course)
            course._add_student(self)

    @property
    def courses(self) -> list[str]:
        return [c.title for c in self._courses]


class Course:
    def __init__(self, title: str, max_students: int):
        self.title = title
        self.max_students = max_students
        self._students: list[Student] = []

    def _add_student(self, student: Student) -> None:
        if len(self._students) >= self.max_students:
            raise ValueError(f"Course {self.title!r} is full")
        self._students.append(student)

    @property
    def enrolled(self) -> list[str]:
        return [s.name for s in self._students]


# ════════════════════════════════════════════════════════════════════
# AGGREGATION — "has" (A has B, but B can exist independently)
# ════════════════════════════════════════════════════════════════════

class Employee:
    def __init__(self, emp_id: int, name: str, role: str):
        self.emp_id = emp_id
        self.name = name
        self.role = role

    def __repr__(self) -> str:
        return f"Employee({self.name!r}, {self.role!r})"


class Department:
    def __init__(self, name: str):
        self.name = name
        self._employees: list[Employee] = []

    def add_employee(self, emp: Employee) -> None:
        """Aggregation: Employee passed in — exists independently."""
        self._employees.append(emp)
        print(f"{emp.name} added to {self.name}")

    def remove_employee(self, emp: Employee) -> None:
        self._employees.remove(emp)
        print(f"{emp.name} left {self.name}")
        # emp still exists after this call!

    def head_count(self) -> int:
        return len(self._employees)

    def __repr__(self) -> str:
        return f"Department({self.name!r}, {self.head_count()} employees)"


# Another aggregation: Library and Books
class Book:
    def __init__(self, isbn: str, title: str, author: str):
        self.isbn = isbn
        self.title = title
        self.author = author

    def __repr__(self) -> str:
        return f"Book({self.title!r})"


class Library:
    def __init__(self, name: str):
        self.name = name
        self._collection: dict[str, Book] = {}

    def add_book(self, book: Book) -> None:
        """Book can exist outside of any library (sold at bookstore, etc.)."""
        self._collection[book.isbn] = book

    def remove_book(self, isbn: str) -> Optional[Book]:
        return self._collection.pop(isbn, None)  # book still exists

    def search(self, title: str) -> list[Book]:
        return [b for b in self._collection.values() if title.lower() in b.title.lower()]


# ════════════════════════════════════════════════════════════════════
# COMPOSITION — "owns" (A owns B; B cannot exist without A)
# ════════════════════════════════════════════════════════════════════

class Room:
    def __init__(self, room_type: str, area_sqft: float):
        self.room_type = room_type
        self.area_sqft = area_sqft

    def __repr__(self) -> str:
        return f"Room({self.room_type!r}, {self.area_sqft}sqft)"


class House:
    def __init__(self, address: str, num_bedrooms: int, num_bathrooms: int):
        self.address = address
        # Composition: Rooms are CREATED by House and die with it
        self._rooms: list[Room] = [
            *[Room("bedroom", 150.0) for _ in range(num_bedrooms)],
            *[Room("bathroom", 60.0) for _ in range(num_bathrooms)],
            Room("living_room", 300.0),
            Room("kitchen", 120.0),
        ]

    @property
    def rooms(self) -> list[Room]:
        return list(self._rooms)

    def total_area(self) -> float:
        return sum(r.area_sqft for r in self._rooms)

    def __repr__(self) -> str:
        return f"House({self.address!r}, {len(self._rooms)} rooms)"


# Real-world: Order and OrderLine (strong composition)
@dataclass
class OrderLine:
    product_name: str
    quantity: int
    unit_price: float

    @property
    def subtotal(self) -> float:
        return self.quantity * self.unit_price


class Order:
    def __init__(self, order_id: str, customer: str):
        self.order_id = order_id
        self.customer = customer
        # OrderLines are created and owned by Order — they have no existence outside it
        self._lines: list[OrderLine] = []

    def add_item(self, product: str, qty: int, price: float) -> None:
        self._lines.append(OrderLine(product, qty, price))

    def remove_item(self, product: str) -> bool:
        original = len(self._lines)
        self._lines = [l for l in self._lines if l.product_name != product]
        return len(self._lines) < original

    def total(self) -> float:
        return sum(line.subtotal for line in self._lines)

    def __repr__(self) -> str:
        return f"Order({self.order_id!r}, {len(self._lines)} items, total=${self.total():.2f})"


# Human body: Heart is part of Human — strong composition
class Heart:
    def __init__(self, bpm: int):
        self.bpm = bpm

    def beat(self) -> str:
        return f"Lub-dub ({self.bpm} bpm)"


class Human:
    def __init__(self, name: str):
        self.name = name
        self._heart = Heart(72)  # created inside — truly owned

    def heartbeat(self) -> str:
        return f"{self.name}'s heart: {self._heart.beat()}"


# ─── Demo ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== ASSOCIATION ===")
    alice = Patient("Alice", "flu")
    bob = Patient("Bob", "fracture")
    dr_smith = Doctor("Smith", "general")
    dr_jones = Doctor("Jones", "orthopedics")

    dr_smith.schedule(alice)
    dr_jones.schedule(bob)
    dr_jones.treat(bob)
    # alice and bob exist independently of both doctors
    print(f"Patients still exist: {alice}, {bob}")

    print("\n=== ASSOCIATION: Student-Course ===")
    py101 = Course("Python 101", max_students=3)
    alice_s = Student("Alice")
    bob_s = Student("Bob")
    alice_s.enroll(py101)
    bob_s.enroll(py101)
    print(f"Course enrolled: {py101.enrolled}")
    print(f"Alice's courses: {alice_s.courses}")

    print("\n=== AGGREGATION ===")
    emp1 = Employee(1, "Carol", "Engineer")
    emp2 = Employee(2, "Dave", "Designer")
    eng_dept = Department("Engineering")
    eng_dept.add_employee(emp1)
    eng_dept.add_employee(emp2)
    print(eng_dept)
    eng_dept.remove_employee(emp1)
    print(f"emp1 still exists after leaving dept: {emp1}")

    print("\n=== AGGREGATION: Library ===")
    book1 = Book("978-0", "Clean Code", "Robert Martin")
    lib = Library("City Library")
    lib.add_book(book1)
    removed = lib.remove_book("978-0")
    print(f"Removed: {removed}")
    print(f"Book still exists: {book1}")  # still alive!

    print("\n=== COMPOSITION ===")
    house = House("123 Main St", num_bedrooms=3, num_bathrooms=2)
    print(house)
    print(f"Total area: {house.total_area()} sqft")
    print(f"Rooms: {house.rooms}")

    print("\n=== COMPOSITION: Order ===")
    order = Order("ORD-001", "Alice")
    order.add_item("Laptop", 1, 999.99)
    order.add_item("Mouse", 2, 29.99)
    order.add_item("Keyboard", 1, 79.99)
    print(order)
    order.remove_item("Mouse")
    print(order)

    print("\n=== COMPOSITION: Human-Heart ===")
    human = Human("Alice")
    print(human.heartbeat())
