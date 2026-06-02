# LLD Problem: Ride Sharing App (Uber/Ola)

**Difficulty:** Hard  
**Patterns used:** Observer, Strategy, State, Factory, Singleton

---

## Problem Statement

Design a ride-sharing application that supports:
1. Rider requests a trip with source and destination
2. Driver accepts/rejects trips
3. Real-time trip tracking (state machine)
4. Dynamic pricing (surge, base, distance-based)
5. Rating system (both ways)
6. Payment processing
7. Trip history

---

## State Diagram (Trip)

```
         [rider requests]
  ──────────────────────►  SEARCHING_DRIVER
                                  │
                         [driver accepts]
                                  ▼
                           DRIVER_ASSIGNED
                                  │
                          [driver arrives]
                                  ▼
                            DRIVER_ARRIVED
                                  │
                           [trip starts]
                                  ▼
                             IN_PROGRESS
                                  │
                        [destination reached]
                                  ▼
                             COMPLETED ──► (payment, rating)
                                  │
                     [driver rejects/cancels]
                                  ▼
                             CANCELLED
```

---

## Class Diagram

```
TripService (Facade)
│ + request_trip(rider, src, dst)
│ + accept_trip(driver, trip_id)
│ + start_trip(driver, trip_id)
│ + end_trip(driver, trip_id)
│ + cancel_trip(trip_id)

Trip
│ - trip_id, rider, driver
│ - source, destination
│ - state: TripState
│ - price: float
│ - start_time, end_time

Driver
│ - driver_id, name, rating
│ - vehicle: Vehicle
│ - location: Location
│ - status: AVAILABLE/ON_TRIP/OFFLINE

Rider
│ - rider_id, name, rating
│ - payment_method

PricingStrategy
├── StandardPricing
├── SurgePricing (time × multiplier)
└── MinimumFarePricing

DriverMatcher (Strategy)
├── NearestDriver
└── HighestRatedDriver
```

---

## Solution

See `solution.py`
