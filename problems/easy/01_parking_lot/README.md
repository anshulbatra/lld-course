# LLD Problem: Parking Lot

**Difficulty:** Easy  
**Patterns used:** Singleton, Factory, Strategy, State

---

## Problem Statement

Design a parking lot system that can:
1. Support multiple floors
2. Support different vehicle types (motorcycle, car, truck)
3. Support different spot types (compact, standard, large)
4. Park and unpark vehicles
5. Track available spots
6. Calculate parking fees

---

## Clarifying Questions (ask in interview)

1. How many floors? How many spots per floor?
2. What vehicle types? (motorcycle, car, truck/bus)
3. Pricing: flat rate? hourly? per vehicle type?
4. Multiple entry/exit points?
5. Reserved spots?
6. Do we need to display a ticket?

---

## Entity Identification

```
Nouns → Classes:
  ParkingLot       → manages floors
  Floor            → manages spots
  ParkingSpot      → individual spot
  Vehicle          → car/motorcycle/truck
  Ticket           → issued on entry, used on exit
  PricingStrategy  → fee calculation
  ParkingAttendant → entry/exit operations (facade)
```

---

## Class Diagram

```
                    ┌─────────────────┐
                    │   ParkingLot    │ (Singleton)
                    ├─────────────────┤
                    │ - floors[]      │
                    │ - entry_panels[]│
                    ├─────────────────┤
                    │ + park(vehicle) │
                    │ + exit(ticket)  │
                    │ + get_available()│
                    └────────┬────────┘
                             │ 1..*
                    ┌────────┴────────┐
                    │     Floor       │
                    ├─────────────────┤
                    │ - floor_num     │
                    │ - spots[]       │
                    ├─────────────────┤
                    │ + find_spot()   │
                    │ + available()   │
                    └────────┬────────┘
                             │ 1..*
               ┌─────────────┴─────────────┐
               │        ParkingSpot         │
               ├───────────────────────────┤
               │ - spot_id                 │
               │ - type: SpotType          │
               │ - state: AVAILABLE/TAKEN  │
               │ - vehicle: Vehicle|None   │
               └───────────────────────────┘

     Vehicle (abstract)
       ├── Motorcycle
       ├── Car
       └── Truck

     PricingStrategy (abstract)
       ├── HourlyPricing
       └── FlatRatePricing

     Ticket
       - ticket_id
       - vehicle
       - spot
       - entry_time
       - exit_time
       - fee
```

---

## Key Design Decisions

1. **Spot assignment:** Vehicle type → spot type mapping (motorcycle→compact, car→standard, truck→large)
2. **Pricing:** Strategy pattern — easy to swap pricing models
3. **Spot finding:** Walk floors in order; first available matching spot
4. **ParkingLot:** Singleton — one lot per system

---

## Solution

See `solution.py`
