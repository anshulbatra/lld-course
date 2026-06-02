# LLD Problem: Elevator System

**Difficulty:** Medium  
**Patterns used:** State, Strategy (scheduling), Observer

---

## Problem Statement

Design an elevator system for a building that:
1. Has multiple elevators
2. Handles floor requests (both inside and outside elevator)
3. Implements a scheduling algorithm (nearest car)
4. Tracks elevator direction (UP/DOWN/IDLE)
5. Opens/closes doors at floors

---

## State Diagram

```
         [request arrives]
IDLE ──────────────────────► MOVING_UP / MOVING_DOWN
  ▲                                    │
  │ [no more requests]      [reached floor]
  │                                    ▼
  └──────────────────────── DOOR_OPEN → DOOR_CLOSED
```

---

## Class Diagram

```
ElevatorController (Singleton)
│ - elevators: list[Elevator]
│ - scheduler: ElevatorScheduler
│ + request_from_floor(floor, direction)
│ + request_inside_elevator(elevator_id, floor)
│ + step() → advance simulation one step

Elevator
│ - elevator_id: str
│ - current_floor: int
│ - state: ElevatorState
│ - direction: Direction
│ - pending_stops: SortedList[int]
│ + add_stop(floor)
│ + step()

ElevatorState (abstract)
├── IdleState
├── MovingState
└── DoorOpenState

ElevatorScheduler (Strategy)
├── NearestCarScheduler
└── ZoningScheduler
```

---

## Solution

See `solution.py`
