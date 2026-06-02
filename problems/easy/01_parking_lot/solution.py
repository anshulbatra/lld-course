"""
Parking Lot — Complete LLD Solution

Patterns used:
  - Singleton (ParkingLot)
  - Factory (Vehicle creation)
  - Strategy (Pricing)
  - State (ParkingSpot availability)
  - Enum (SpotType, VehicleType)
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Optional
import threading
import uuid


# ─── Enums ────────────────────────────────────────────────────────────────────

class VehicleType(Enum):
    MOTORCYCLE = auto()
    CAR = auto()
    TRUCK = auto()


class SpotType(Enum):
    COMPACT = auto()   # motorcycles
    STANDARD = auto()  # cars
    LARGE = auto()     # trucks


class SpotState(Enum):
    AVAILABLE = auto()
    OCCUPIED = auto()


# ─── Vehicle (Abstraction + Factory) ─────────────────────────────────────────

class Vehicle(ABC):
    def __init__(self, license_plate: str):
        self.license_plate = license_plate

    @property
    @abstractmethod
    def vehicle_type(self) -> VehicleType: ...

    @property
    @abstractmethod
    def required_spot_type(self) -> SpotType: ...

    def __repr__(self) -> str:
        return f"{self.vehicle_type.name}({self.license_plate})"


class Motorcycle(Vehicle):
    @property
    def vehicle_type(self) -> VehicleType:
        return VehicleType.MOTORCYCLE

    @property
    def required_spot_type(self) -> SpotType:
        return SpotType.COMPACT


class Car(Vehicle):
    @property
    def vehicle_type(self) -> VehicleType:
        return VehicleType.CAR

    @property
    def required_spot_type(self) -> SpotType:
        return SpotType.STANDARD


class Truck(Vehicle):
    @property
    def vehicle_type(self) -> VehicleType:
        return VehicleType.TRUCK

    @property
    def required_spot_type(self) -> SpotType:
        return SpotType.LARGE


class VehicleFactory:
    @staticmethod
    def create(vehicle_type: VehicleType, license_plate: str) -> Vehicle:
        types = {
            VehicleType.MOTORCYCLE: Motorcycle,
            VehicleType.CAR: Car,
            VehicleType.TRUCK: Truck,
        }
        klass = types.get(vehicle_type)
        if not klass:
            raise ValueError(f"Unknown vehicle type: {vehicle_type}")
        return klass(license_plate)


# ─── Pricing Strategy ─────────────────────────────────────────────────────────

class PricingStrategy(ABC):
    @abstractmethod
    def calculate(self, entry: datetime, exit: datetime, vehicle_type: VehicleType) -> float:
        ...


class HourlyPricing(PricingStrategy):
    _rates = {
        VehicleType.MOTORCYCLE: 1.5,
        VehicleType.CAR: 2.5,
        VehicleType.TRUCK: 4.0,
    }

    def calculate(self, entry: datetime, exit: datetime, vehicle_type: VehicleType) -> float:
        hours = max(1, (exit - entry).seconds // 3600 + 1)  # minimum 1 hour
        return hours * self._rates[vehicle_type]


class FlatRatePricing(PricingStrategy):
    _rates = {
        VehicleType.MOTORCYCLE: 5.0,
        VehicleType.CAR: 10.0,
        VehicleType.TRUCK: 20.0,
    }

    def calculate(self, entry: datetime, exit: datetime, vehicle_type: VehicleType) -> float:
        return self._rates[vehicle_type]


# ─── Ticket ───────────────────────────────────────────────────────────────────

@dataclass
class Ticket:
    ticket_id: str
    vehicle: Vehicle
    spot: "ParkingSpot"
    entry_time: datetime
    exit_time: Optional[datetime] = None
    fee: float = 0.0

    @property
    def is_active(self) -> bool:
        return self.exit_time is None

    def __repr__(self) -> str:
        status = "ACTIVE" if self.is_active else f"CLOSED (${self.fee:.2f})"
        return f"Ticket({self.ticket_id[:8]}... | {self.vehicle} | {status})"


# ─── ParkingSpot ──────────────────────────────────────────────────────────────

class ParkingSpot:
    def __init__(self, spot_id: str, floor: int, spot_type: SpotType):
        self.spot_id = spot_id
        self.floor = floor
        self.spot_type = spot_type
        self._state = SpotState.AVAILABLE
        self._vehicle: Optional[Vehicle] = None

    def assign(self, vehicle: Vehicle) -> None:
        if self._state != SpotState.AVAILABLE:
            raise RuntimeError(f"Spot {self.spot_id} is not available")
        self._vehicle = vehicle
        self._state = SpotState.OCCUPIED

    def free(self) -> None:
        self._vehicle = None
        self._state = SpotState.AVAILABLE

    @property
    def is_available(self) -> bool:
        return self._state == SpotState.AVAILABLE

    @property
    def vehicle(self) -> Optional[Vehicle]:
        return self._vehicle

    def can_fit(self, vehicle: Vehicle) -> bool:
        return self.spot_type == vehicle.required_spot_type and self.is_available

    def __repr__(self) -> str:
        status = "FREE" if self.is_available else f"TAKEN({self._vehicle})"
        return f"Spot({self.spot_id}, F{self.floor}, {self.spot_type.name}, {status})"


# ─── Floor ────────────────────────────────────────────────────────────────────

class Floor:
    def __init__(self, floor_number: int, spots: list[ParkingSpot]):
        self.floor_number = floor_number
        self._spots = spots

    def find_available_spot(self, vehicle: Vehicle) -> Optional[ParkingSpot]:
        return next((s for s in self._spots if s.can_fit(vehicle)), None)

    def available_spots(self, spot_type: Optional[SpotType] = None) -> list[ParkingSpot]:
        spots = [s for s in self._spots if s.is_available]
        if spot_type:
            spots = [s for s in spots if s.spot_type == spot_type]
        return spots

    def total_spots(self) -> int:
        return len(self._spots)

    def __repr__(self) -> str:
        available = len(self.available_spots())
        return f"Floor({self.floor_number}, {available}/{self.total_spots()} available)"


# ─── ParkingLot (Singleton) ───────────────────────────────────────────────────

class ParkingLot:
    _instance: Optional["ParkingLot"] = None
    _lock = threading.Lock()

    def __new__(cls) -> "ParkingLot":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self._floors: list[Floor] = []
            self._active_tickets: dict[str, Ticket] = {}  # ticket_id → Ticket
            self._pricing: PricingStrategy = HourlyPricing()
            self._ops_lock = threading.Lock()

    @classmethod
    def reset(cls) -> None:
        """For testing — allow re-initialization."""
        cls._instance = None

    def set_pricing(self, strategy: PricingStrategy) -> None:
        self._pricing = strategy

    def add_floor(self, floor: Floor) -> None:
        self._floors.append(floor)

    def park(self, vehicle: Vehicle) -> Optional[Ticket]:
        with self._ops_lock:
            spot = self._find_spot(vehicle)
            if not spot:
                print(f"  No available spot for {vehicle}")
                return None

            spot.assign(vehicle)
            ticket = Ticket(
                ticket_id=str(uuid.uuid4()),
                vehicle=vehicle,
                spot=spot,
                entry_time=datetime.now(),
            )
            self._active_tickets[ticket.ticket_id] = ticket
            print(f"  Parked {vehicle} at {spot}")
            return ticket

    def exit(self, ticket: Ticket) -> float:
        with self._ops_lock:
            if not ticket.is_active:
                raise ValueError(f"Ticket {ticket.ticket_id} already closed")

            ticket.exit_time = datetime.now()
            ticket.fee = self._pricing.calculate(
                ticket.entry_time,
                ticket.exit_time,
                ticket.vehicle.vehicle_type,
            )
            ticket.spot.free()
            del self._active_tickets[ticket.ticket_id]
            print(f"  Exited: {ticket.vehicle} | Fee: ${ticket.fee:.2f}")
            return ticket.fee

    def _find_spot(self, vehicle: Vehicle) -> Optional[ParkingSpot]:
        for floor in self._floors:
            spot = floor.find_available_spot(vehicle)
            if spot:
                return spot
        return None

    def get_availability(self) -> dict:
        result = {}
        for floor in self._floors:
            result[f"floor_{floor.floor_number}"] = {
                spot_type.name: len(floor.available_spots(spot_type))
                for spot_type in SpotType
            }
        return result

    def total_available(self) -> int:
        return sum(len(f.available_spots()) for f in self._floors)

    def __repr__(self) -> str:
        return f"ParkingLot({len(self._floors)} floors, {self.total_available()} spots available)"


# ─── Factory function to build a lot ─────────────────────────────────────────

def build_parking_lot(
    num_floors: int,
    compact_per_floor: int,
    standard_per_floor: int,
    large_per_floor: int,
) -> ParkingLot:
    ParkingLot.reset()
    lot = ParkingLot()
    for f in range(1, num_floors + 1):
        spots: list[ParkingSpot] = []
        for i in range(compact_per_floor):
            spots.append(ParkingSpot(f"F{f}C{i+1}", f, SpotType.COMPACT))
        for i in range(standard_per_floor):
            spots.append(ParkingSpot(f"F{f}S{i+1}", f, SpotType.STANDARD))
        for i in range(large_per_floor):
            spots.append(ParkingSpot(f"F{f}L{i+1}", f, SpotType.LARGE))
        lot.add_floor(Floor(f, spots))
    return lot


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Building Parking Lot ===")
    lot = build_parking_lot(
        num_floors=3,
        compact_per_floor=5,
        standard_per_floor=10,
        large_per_floor=3,
    )
    print(f"Lot: {lot}")
    print(f"Availability: {lot.get_availability()}")

    print("\n=== Parking Vehicles ===")
    car = VehicleFactory.create(VehicleType.CAR, "ABC-123")
    moto = VehicleFactory.create(VehicleType.MOTORCYCLE, "MOTO-1")
    truck = VehicleFactory.create(VehicleType.TRUCK, "BIG-TRUCK")

    t1 = lot.park(car)
    t2 = lot.park(moto)
    t3 = lot.park(truck)

    print(f"\nActive tickets: {t1}, {t2}")
    print(f"Available after parking: {lot.total_available()}")

    print("\n=== Exiting ===")
    import time
    time.sleep(0.1)
    fee1 = lot.exit(t1)
    fee2 = lot.exit(t2)
    print(f"\nFees: car=${fee1:.2f}, motorcycle=${fee2:.2f}")
    print(f"Available after exit: {lot.total_available()}")

    print("\n=== Switching Pricing Strategy ===")
    lot.set_pricing(FlatRatePricing())
    car2 = VehicleFactory.create(VehicleType.CAR, "XYZ-999")
    t4 = lot.park(car2)
    fee4 = lot.exit(t4)
    print(f"Flat rate for car: ${fee4:.2f}")

    print("\n=== Full lot scenario ===")
    # Park until full
    tickets = []
    for i in range(100):  # more than capacity
        c = VehicleFactory.create(VehicleType.CAR, f"CAR-{i:03d}")
        t = lot.park(c)
        if t:
            tickets.append(t)
    print(f"Parked {len(tickets)} cars")
    print(f"Remaining standard spots: {lot.total_available()}")
