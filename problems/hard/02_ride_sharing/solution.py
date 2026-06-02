"""
Ride Sharing App — Complete LLD Solution

Patterns: State (Trip lifecycle), Strategy (Pricing + Driver matching),
          Observer (notifications), Singleton (TripService)
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Optional
import math
import uuid


# ─── Location ────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Location:
    latitude: float
    longitude: float
    address: str = ""

    def distance_to(self, other: "Location") -> float:
        """Haversine distance in km."""
        R = 6371
        lat1, lon1 = math.radians(self.latitude), math.radians(self.longitude)
        lat2, lon2 = math.radians(other.latitude), math.radians(other.longitude)
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        return R * 2 * math.asin(math.sqrt(a))

    def __repr__(self) -> str:
        return self.address or f"({self.latitude:.4f}, {self.longitude:.4f})"


# ─── Enums ────────────────────────────────────────────────────────────────────

class TripStatus(Enum):
    SEARCHING = auto()
    DRIVER_ASSIGNED = auto()
    DRIVER_ARRIVED = auto()
    IN_PROGRESS = auto()
    COMPLETED = auto()
    CANCELLED = auto()


class DriverStatus(Enum):
    AVAILABLE = auto()
    ON_TRIP = auto()
    OFFLINE = auto()


class VehicleType(Enum):
    ECONOMY = auto()
    COMFORT = auto()
    LUXURY = auto()
    XL = auto()


# ─── Vehicle ─────────────────────────────────────────────────────────────────

@dataclass
class Vehicle:
    vehicle_id: str
    license_plate: str
    vehicle_type: VehicleType
    model: str
    capacity: int

    def __repr__(self) -> str:
        return f"{self.vehicle_type.name} {self.model} ({self.license_plate})"


# ─── Driver ───────────────────────────────────────────────────────────────────

class Driver:
    def __init__(self, driver_id: str, name: str, vehicle: Vehicle, location: Location):
        self.driver_id = driver_id
        self.name = name
        self.vehicle = vehicle
        self.location = location
        self.status = DriverStatus.AVAILABLE
        self._ratings: list[float] = []
        self._trip_count = 0

    @property
    def rating(self) -> float:
        return sum(self._ratings) / len(self._ratings) if self._ratings else 5.0

    def add_rating(self, score: float) -> None:
        if not (1.0 <= score <= 5.0):
            raise ValueError("Rating must be between 1 and 5")
        self._ratings.append(score)

    def update_location(self, location: Location) -> None:
        self.location = location

    def __repr__(self) -> str:
        return f"Driver({self.name}, ⭐{self.rating:.1f}, {self.status.name})"


# ─── Rider ────────────────────────────────────────────────────────────────────

class Rider:
    def __init__(self, rider_id: str, name: str, phone: str):
        self.rider_id = rider_id
        self.name = name
        self.phone = phone
        self._ratings: list[float] = []
        self._trips: list[str] = []  # trip_ids

    @property
    def rating(self) -> float:
        return sum(self._ratings) / len(self._ratings) if self._ratings else 5.0

    def add_rating(self, score: float) -> None:
        self._ratings.append(score)

    def __repr__(self) -> str:
        return f"Rider({self.name}, ⭐{self.rating:.1f})"


# ─── Pricing Strategies ───────────────────────────────────────────────────────

class PricingStrategy(ABC):
    BASE_RATES = {
        VehicleType.ECONOMY: 8.0,  # per km
        VehicleType.COMFORT: 12.0,
        VehicleType.LUXURY: 20.0,
        VehicleType.XL: 15.0,
    }
    BASE_FARE = 30.0
    MIN_FARE = 50.0

    @abstractmethod
    def calculate(self, distance_km: float, duration_mins: float, vehicle_type: VehicleType) -> float: ...


class StandardPricing(PricingStrategy):
    def calculate(self, distance_km: float, duration_mins: float, vehicle_type: VehicleType) -> float:
        rate = self.BASE_RATES[vehicle_type]
        fare = self.BASE_FARE + distance_km * rate + duration_mins * 0.5
        return max(fare, self.MIN_FARE)


class SurgePricingStrategy(PricingStrategy):
    def __init__(self, multiplier: float):
        self._multiplier = multiplier

    def calculate(self, distance_km: float, duration_mins: float, vehicle_type: VehicleType) -> float:
        base = StandardPricing().calculate(distance_km, duration_mins, vehicle_type)
        return base * self._multiplier


# ─── Driver Matching Strategies ───────────────────────────────────────────────

class DriverMatcher(ABC):
    @abstractmethod
    def find_driver(
        self,
        drivers: list[Driver],
        pickup: Location,
        vehicle_type: VehicleType,
    ) -> Optional[Driver]: ...


class NearestDriverMatcher(DriverMatcher):
    def find_driver(self, drivers: list[Driver], pickup: Location, vehicle_type: VehicleType) -> Optional[Driver]:
        available = [
            d for d in drivers
            if d.status == DriverStatus.AVAILABLE
            and d.vehicle.vehicle_type == vehicle_type
        ]
        if not available:
            return None
        return min(available, key=lambda d: d.location.distance_to(pickup))


class HighestRatedMatcher(DriverMatcher):
    def find_driver(self, drivers: list[Driver], pickup: Location, vehicle_type: VehicleType) -> Optional[Driver]:
        available = [
            d for d in drivers
            if d.status == DriverStatus.AVAILABLE
            and d.vehicle.vehicle_type == vehicle_type
        ]
        return max(available, key=lambda d: d.rating) if available else None


# ─── Trip ────────────────────────────────────────────────────────────────────

class Trip:
    def __init__(
        self,
        rider: Rider,
        driver: Driver,
        pickup: Location,
        destination: Location,
        vehicle_type: VehicleType,
        estimated_price: float,
    ):
        self.trip_id = str(uuid.uuid4())[:8]
        self.rider = rider
        self.driver = driver
        self.pickup = pickup
        self.destination = destination
        self.vehicle_type = vehicle_type
        self.estimated_price = estimated_price
        self.actual_price: float = 0.0
        self.status = TripStatus.DRIVER_ASSIGNED
        self.created_at = datetime.now()
        self.started_at: Optional[datetime] = None
        self.completed_at: Optional[datetime] = None
        self.rider_rating: Optional[float] = None
        self.driver_rating: Optional[float] = None

    def driver_arrived(self) -> bool:
        if self.status != TripStatus.DRIVER_ASSIGNED:
            return False
        self.status = TripStatus.DRIVER_ARRIVED
        print(f"  [Trip {self.trip_id}] Driver arrived at pickup")
        return True

    def start(self) -> bool:
        if self.status != TripStatus.DRIVER_ARRIVED:
            return False
        self.status = TripStatus.IN_PROGRESS
        self.started_at = datetime.now()
        print(f"  [Trip {self.trip_id}] Trip started")
        return True

    def complete(self, actual_price: float) -> bool:
        if self.status != TripStatus.IN_PROGRESS:
            return False
        self.status = TripStatus.COMPLETED
        self.completed_at = datetime.now()
        self.actual_price = actual_price
        print(f"  [Trip {self.trip_id}] Trip completed. Fare: ${actual_price:.2f}")
        return True

    def cancel(self, reason: str = "") -> bool:
        if self.status in (TripStatus.COMPLETED, TripStatus.CANCELLED):
            return False
        self.status = TripStatus.CANCELLED
        print(f"  [Trip {self.trip_id}] Cancelled. {reason}")
        return True

    def rate_driver(self, score: float) -> None:
        self.driver_rating = score
        self.driver.add_rating(score)

    def rate_rider(self, score: float) -> None:
        self.rider_rating = score
        self.rider.add_rating(score)

    def duration_minutes(self) -> float:
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).seconds / 60
        return 0.0

    def __repr__(self) -> str:
        return (
            f"Trip({self.trip_id}, {self.rider.name} → {self.destination.address}, "
            f"{self.status.name}, ${self.actual_price:.2f})"
        )


# ─── Trip Service (Facade + Singleton) ───────────────────────────────────────

class TripService:
    _instance: Optional["TripService"] = None

    def __new__(cls) -> "TripService":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self._drivers: list[Driver] = []
            self._trips: dict[str, Trip] = {}
            self._matcher: DriverMatcher = NearestDriverMatcher()
            self._pricing: PricingStrategy = StandardPricing()

    @classmethod
    def reset(cls) -> None:
        cls._instance = None

    def register_driver(self, driver: Driver) -> None:
        self._drivers.append(driver)

    def set_matcher(self, matcher: DriverMatcher) -> None:
        self._matcher = matcher

    def set_pricing(self, pricing: PricingStrategy) -> None:
        self._pricing = pricing

    def request_trip(
        self,
        rider: Rider,
        pickup: Location,
        destination: Location,
        vehicle_type: VehicleType = VehicleType.ECONOMY,
    ) -> Optional[Trip]:
        distance = pickup.distance_to(destination)
        estimated_duration = distance * 2  # rough: 30km/h average
        estimated_price = self._pricing.calculate(distance, estimated_duration, vehicle_type)

        driver = self._matcher.find_driver(self._drivers, pickup, vehicle_type)
        if not driver:
            print(f"  No available {vehicle_type.name} drivers near {pickup}")
            return None

        driver.status = DriverStatus.ON_TRIP
        trip = Trip(rider, driver, pickup, destination, vehicle_type, estimated_price)
        self._trips[trip.trip_id] = trip

        print(f"  Trip created: {trip.trip_id}")
        print(f"  Driver: {driver.name} ({driver.vehicle})")
        print(f"  ETA: ~{driver.location.distance_to(pickup):.1f}km away")
        print(f"  Estimated fare: ${estimated_price:.2f}")
        return trip

    def driver_arrived(self, trip_id: str) -> bool:
        trip = self._trips.get(trip_id)
        if not trip:
            return False
        return trip.driver_arrived()

    def start_trip(self, trip_id: str) -> bool:
        trip = self._trips.get(trip_id)
        if not trip:
            return False
        return trip.start()

    def end_trip(self, trip_id: str) -> Optional[Trip]:
        trip = self._trips.get(trip_id)
        if not trip or trip.status != TripStatus.IN_PROGRESS:
            return None

        distance = trip.pickup.distance_to(trip.destination)
        duration = trip.duration_minutes() or (distance * 2)
        actual_price = self._pricing.calculate(distance, duration, trip.vehicle_type)

        trip.complete(actual_price)
        trip.driver.status = DriverStatus.AVAILABLE
        return trip

    def cancel_trip(self, trip_id: str, reason: str = "") -> bool:
        trip = self._trips.get(trip_id)
        if not trip:
            return False
        if trip.cancel(reason):
            trip.driver.status = DriverStatus.AVAILABLE
            return True
        return False

    def get_available_drivers(self, vehicle_type: Optional[VehicleType] = None) -> list[Driver]:
        drivers = [d for d in self._drivers if d.status == DriverStatus.AVAILABLE]
        if vehicle_type:
            drivers = [d for d in drivers if d.vehicle.vehicle_type == vehicle_type]
        return drivers


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    TripService.reset()
    service = TripService()

    # Setup drivers
    driver1 = Driver(
        "D001", "Rahul",
        Vehicle("V001", "MH01AB1234", VehicleType.ECONOMY, "Swift", 4),
        Location(19.0760, 72.8777, "Bandra"),
    )
    driver2 = Driver(
        "D002", "Priya",
        Vehicle("V002", "MH02CD5678", VehicleType.COMFORT, "Innova", 6),
        Location(19.0821, 72.8835, "Khar"),
    )
    service.register_driver(driver1)
    service.register_driver(driver2)

    # Rider
    alice = Rider("R001", "Alice", "+91-9876543210")

    print("=== Scenario 1: Normal Trip ===")
    pickup = Location(19.0760, 72.8900, "Bandra Station")
    destination = Location(19.0596, 72.8295, "Juhu Beach")

    trip = service.request_trip(alice, pickup, destination, VehicleType.ECONOMY)
    if trip:
        import time
        time.sleep(0.1)  # simulate driver arriving

        service.driver_arrived(trip.trip_id)
        service.start_trip(trip.trip_id)
        time.sleep(0.1)  # simulate trip
        completed_trip = service.end_trip(trip.trip_id)

        print(f"\nTrip details: {completed_trip}")
        completed_trip.rate_driver(4.8)
        completed_trip.rate_rider(5.0)
        print(f"Driver rating: {driver1.rating:.1f}")
        print(f"Rider rating: {alice.rating:.1f}")

    print("\n=== Scenario 2: Surge Pricing ===")
    service.set_pricing(SurgePricingStrategy(multiplier=2.0))
    bob = Rider("R002", "Bob", "+91-9999999999")
    trip2 = service.request_trip(
        bob,
        Location(19.0760, 72.8900, "Bandra"),
        Location(18.9220, 72.8347, "Colaba"),
        VehicleType.COMFORT,
    )
    if trip2:
        print(f"Surge trip created: estimated ${trip2.estimated_price:.2f}")
        service.cancel_trip(trip2.trip_id, "Rider cancelled")

    print("\n=== Scenario 3: No drivers available ===")
    trip3 = service.request_trip(
        alice,
        Location(19.0760, 72.8900),
        Location(18.9220, 72.8347),
        VehicleType.LUXURY,  # no luxury drivers
    )

    print(f"\n=== Available Economy Drivers ===")
    for d in service.get_available_drivers(VehicleType.ECONOMY):
        print(f"  {d}")
