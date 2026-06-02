"""
Elevator System — Complete LLD Solution

Patterns: State (elevator behavior), Strategy (scheduling), Observer (notifications)
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional


class Direction(Enum):
    UP = auto()
    DOWN = auto()
    IDLE = auto()


class ElevatorStatus(Enum):
    IDLE = auto()
    MOVING = auto()
    DOOR_OPEN = auto()
    MAINTENANCE = auto()


# ─── Elevator State ───────────────────────────────────────────────────────────

class ElevatorState(ABC):
    @abstractmethod
    def step(self, elevator: "Elevator") -> None: ...

    @property
    @abstractmethod
    def name(self) -> str: ...


class IdleState(ElevatorState):
    @property
    def name(self) -> str:
        return "IDLE"

    def step(self, elevator: "Elevator") -> None:
        if elevator.has_pending_stops():
            next_floor = elevator.next_stop()
            if next_floor > elevator.current_floor:
                elevator.direction = Direction.UP
            elif next_floor < elevator.current_floor:
                elevator.direction = Direction.DOWN
            elevator.transition_to(elevator.moving_state)
        # else stay idle


class MovingState(ElevatorState):
    @property
    def name(self) -> str:
        return "MOVING"

    def step(self, elevator: "Elevator") -> None:
        if elevator.direction == Direction.UP:
            elevator.current_floor += 1
        elif elevator.direction == Direction.DOWN:
            elevator.current_floor -= 1

        print(f"  [Elevator {elevator.elevator_id}] Floor {elevator.current_floor}")

        if elevator.current_floor in elevator.pending_stops:
            elevator.pending_stops.discard(elevator.current_floor)
            elevator.transition_to(elevator.door_open_state)
        elif not elevator.has_pending_stops():
            elevator.direction = Direction.IDLE
            elevator.transition_to(elevator.idle_state)


class DoorOpenState(ElevatorState):
    @property
    def name(self) -> str:
        return "DOOR_OPEN"

    def step(self, elevator: "Elevator") -> None:
        print(f"  [Elevator {elevator.elevator_id}] Doors OPEN at floor {elevator.current_floor}")
        elevator.transition_to(elevator.door_closed_state)


class DoorClosedState(ElevatorState):
    @property
    def name(self) -> str:
        return "DOOR_CLOSED"

    def step(self, elevator: "Elevator") -> None:
        print(f"  [Elevator {elevator.elevator_id}] Doors CLOSED")
        if elevator.has_pending_stops():
            next_floor = elevator.next_stop()
            if next_floor != elevator.current_floor:
                elevator.direction = Direction.UP if next_floor > elevator.current_floor else Direction.DOWN
                elevator.transition_to(elevator.moving_state)
            else:
                elevator.pending_stops.discard(elevator.current_floor)
                elevator.transition_to(elevator.door_open_state)
        else:
            elevator.direction = Direction.IDLE
            elevator.transition_to(elevator.idle_state)


# ─── Elevator ────────────────────────────────────────────────────────────────

class Elevator:
    def __init__(self, elevator_id: str, num_floors: int, initial_floor: int = 1):
        self.elevator_id = elevator_id
        self.current_floor = initial_floor
        self.num_floors = num_floors
        self.direction = Direction.IDLE
        self.pending_stops: set[int] = set()

        # States
        self.idle_state = IdleState()
        self.moving_state = MovingState()
        self.door_open_state = DoorOpenState()
        self.door_closed_state = DoorClosedState()
        self._state: ElevatorState = self.idle_state

    def transition_to(self, state: ElevatorState) -> None:
        self._state = state

    def step(self) -> None:
        self._state.step(self)

    def add_stop(self, floor: int) -> None:
        if 1 <= floor <= self.num_floors:
            self.pending_stops.add(floor)

    def has_pending_stops(self) -> bool:
        return len(self.pending_stops) > 0

    def next_stop(self) -> int:
        if not self.pending_stops:
            return self.current_floor
        if self.direction == Direction.UP or self.direction == Direction.IDLE:
            above = [f for f in self.pending_stops if f >= self.current_floor]
            if above:
                return min(above)
        below = [f for f in self.pending_stops if f <= self.current_floor]
        if below:
            return max(below)
        return min(self.pending_stops)

    @property
    def state_name(self) -> str:
        return self._state.name

    def __repr__(self) -> str:
        return (
            f"Elevator({self.elevator_id}, floor={self.current_floor}, "
            f"{self.state_name}, stops={self.pending_stops})"
        )


# ─── Scheduling Strategy ─────────────────────────────────────────────────────

class ElevatorScheduler(ABC):
    @abstractmethod
    def select_elevator(
        self, elevators: list[Elevator], floor: int, direction: Direction
    ) -> Optional[Elevator]: ...


class NearestCarScheduler(ElevatorScheduler):
    def select_elevator(
        self, elevators: list[Elevator], floor: int, direction: Direction
    ) -> Optional[Elevator]:
        available = [e for e in elevators if e.state_name != "MAINTENANCE"]
        if not available:
            return None

        def score(e: Elevator) -> int:
            distance = abs(e.current_floor - floor)
            # Prefer elevators moving in the right direction
            if e.direction == direction or e.direction == Direction.IDLE:
                return distance
            return distance + 100  # penalty for wrong direction

        return min(available, key=score)


class ZoningScheduler(ElevatorScheduler):
    """Assign each elevator to a zone of floors."""

    def __init__(self, num_floors: int, num_elevators: int):
        zone_size = num_floors // num_elevators
        self._zones = [
            (i * zone_size + 1, (i + 1) * zone_size)
            for i in range(num_elevators)
        ]

    def select_elevator(
        self, elevators: list[Elevator], floor: int, direction: Direction
    ) -> Optional[Elevator]:
        for i, (low, high) in enumerate(self._zones):
            if low <= floor <= high and i < len(elevators):
                return elevators[i]
        return NearestCarScheduler().select_elevator(elevators, floor, direction)


# ─── Elevator Controller ──────────────────────────────────────────────────────

class ElevatorController:
    _instance: Optional["ElevatorController"] = None

    def __new__(cls) -> "ElevatorController":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self._elevators: list[Elevator] = []
            self._num_floors = 10
            self._scheduler: ElevatorScheduler = NearestCarScheduler()

    @classmethod
    def reset(cls) -> None:
        cls._instance = None

    def setup(self, num_floors: int, num_elevators: int) -> None:
        self._num_floors = num_floors
        self._elevators = [
            Elevator(f"E{i+1}", num_floors, initial_floor=1)
            for i in range(num_elevators)
        ]
        self._scheduler = NearestCarScheduler()
        print(f"Setup: {num_elevators} elevators, {num_floors} floors")

    def set_scheduler(self, scheduler: ElevatorScheduler) -> None:
        self._scheduler = scheduler

    def request_from_floor(self, floor: int, direction: Direction) -> None:
        print(f"  Floor request: floor {floor}, going {direction.name}")
        elevator = self._scheduler.select_elevator(self._elevators, floor, direction)
        if elevator:
            elevator.add_stop(floor)
            print(f"  Assigned to: {elevator.elevator_id}")
        else:
            print("  No elevator available!")

    def request_inside(self, elevator_id: str, floor: int) -> None:
        elevator = next((e for e in self._elevators if e.elevator_id == elevator_id), None)
        if elevator:
            elevator.add_stop(floor)
            print(f"  Inside request: Elevator {elevator_id} → floor {floor}")

    def step_all(self) -> None:
        for elevator in self._elevators:
            elevator.step()

    def run_until_idle(self, max_steps: int = 50) -> None:
        for step in range(max_steps):
            all_idle = all(
                e.state_name == "IDLE" and not e.pending_stops
                for e in self._elevators
            )
            if all_idle:
                print(f"  All elevators idle after {step} steps")
                return
            print(f"\n--- Step {step + 1} ---")
            self.step_all()

    def status(self) -> None:
        for e in self._elevators:
            print(f"  {e}")


if __name__ == "__main__":
    ElevatorController.reset()
    ctrl = ElevatorController()
    ctrl.setup(num_floors=10, num_elevators=2)

    print("\n=== Initial Status ===")
    ctrl.status()

    print("\n=== Floor Requests ===")
    ctrl.request_from_floor(5, Direction.UP)
    ctrl.request_from_floor(3, Direction.DOWN)
    ctrl.request_from_floor(8, Direction.UP)

    print("\n=== Inside Elevator Requests ===")
    ctrl.request_inside("E1", 9)
    ctrl.request_inside("E2", 1)

    print("\n=== Running Simulation ===")
    ctrl.run_until_idle(max_steps=30)

    print("\n=== Final Status ===")
    ctrl.status()
