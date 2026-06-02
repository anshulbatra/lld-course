"""
Snake and Ladder — Complete LLD Solution
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional
import random


class GameStatus(Enum):
    WAITING = auto()
    ACTIVE = auto()
    FINISHED = auto()


@dataclass
class Player:
    name: str
    position: int = 0
    num_rolls: int = 0

    def move_to(self, position: int) -> None:
        self.position = position
        self.num_rolls += 1

    @property
    def has_won(self) -> bool:
        return self.position == 100

    def __repr__(self) -> str:
        return f"Player({self.name}, pos={self.position})"


class Dice:
    def __init__(self, sides: int = 6, num_dice: int = 1):
        self._sides = sides
        self._num_dice = num_dice

    def roll(self) -> int:
        return sum(random.randint(1, self._sides) for _ in range(self._num_dice))


class Board:
    BOARD_SIZE = 100

    def __init__(self):
        self._snakes: dict[int, int] = {}   # head → tail
        self._ladders: dict[int, int] = {}  # bottom → top
        self._setup_default()

    def _setup_default(self) -> None:
        snakes = {
            97: 78, 95: 56, 88: 24, 62: 18,
            48: 26, 36: 6, 32: 10,
        }
        ladders = {
            4: 14, 9: 31, 20: 38, 28: 84,
            40: 59, 51: 67, 63: 81, 71: 91,
        }
        for head, tail in snakes.items():
            self.add_snake(head, tail)
        for bottom, top in ladders.items():
            self.add_ladder(bottom, top)

    def add_snake(self, head: int, tail: int) -> None:
        if not (1 <= tail < head <= self.BOARD_SIZE):
            raise ValueError(f"Invalid snake: {head} → {tail}")
        if head in self._ladders:
            raise ValueError(f"Square {head} already has a ladder")
        self._snakes[head] = tail

    def add_ladder(self, bottom: int, top: int) -> None:
        if not (1 <= bottom < top <= self.BOARD_SIZE):
            raise ValueError(f"Invalid ladder: {bottom} → {top}")
        if bottom in self._snakes:
            raise ValueError(f"Square {bottom} already has a snake")
        self._ladders[bottom] = top

    def get_destination(self, current: int, roll: int) -> tuple[int, str]:
        """Returns (new_position, event_description)."""
        new_pos = current + roll

        if new_pos > self.BOARD_SIZE:
            return current, f"rolled {roll} but would go past 100, stays at {current}"

        event = f"rolled {roll}, moved to {new_pos}"

        if new_pos in self._snakes:
            tail = self._snakes[new_pos]
            event += f" 🐍 Snake! Slides down to {tail}"
            new_pos = tail
        elif new_pos in self._ladders:
            top = self._ladders[new_pos]
            event += f" 🪜 Ladder! Climbs up to {top}"
            new_pos = top

        return new_pos, event

    def display_board(self) -> None:
        print("Snakes:", {f"{h}→{t}" for h, t in self._snakes.items()})
        print("Ladders:", {f"{b}→{t}" for b, t in self._ladders.items()})


@dataclass
class TurnRecord:
    player_name: str
    roll: int
    from_pos: int
    to_pos: int
    event: str


class Game:
    MIN_PLAYERS = 2
    MAX_PLAYERS = 6

    def __init__(self):
        self._board = Board()
        self._dice = Dice()
        self._players: list[Player] = []
        self._current_idx = 0
        self._status = GameStatus.WAITING
        self._history: list[TurnRecord] = []
        self._winner: Optional[Player] = None

    def add_player(self, name: str) -> Player:
        if self._status != GameStatus.WAITING:
            raise RuntimeError("Cannot add players after game starts")
        if len(self._players) >= self.MAX_PLAYERS:
            raise RuntimeError(f"Maximum {self.MAX_PLAYERS} players allowed")
        player = Player(name)
        self._players.append(player)
        return player

    def start(self) -> None:
        if len(self._players) < self.MIN_PLAYERS:
            raise RuntimeError(f"Need at least {self.MIN_PLAYERS} players")
        self._status = GameStatus.ACTIVE
        print(f"Game started with {len(self._players)} players!")
        self._board.display_board()

    def play_turn(self) -> Optional[Player]:
        if self._status != GameStatus.ACTIVE:
            return None

        player = self._players[self._current_idx]
        roll = self._dice.roll()
        from_pos = player.position
        new_pos, event = self._board.get_destination(from_pos, roll)
        player.move_to(new_pos)

        record = TurnRecord(player.name, roll, from_pos, new_pos, event)
        self._history.append(record)
        print(f"  {player.name}: {event} (now at {new_pos})")

        if player.has_won:
            self._status = GameStatus.FINISHED
            self._winner = player
            print(f"\n🎉 {player.name} WINS in {player.num_rolls} rolls!")
            return player

        self._current_idx = (self._current_idx + 1) % len(self._players)
        return None

    def play_full_game(self, max_turns: int = 500) -> Optional[Player]:
        self.start()
        for _ in range(max_turns):
            winner = self.play_turn()
            if winner:
                return winner
        print("Game draw — too many turns!")
        return None

    def get_standings(self) -> list[tuple[str, int]]:
        return sorted(
            [(p.name, p.position) for p in self._players],
            key=lambda x: x[1],
            reverse=True,
        )

    @property
    def is_over(self) -> bool:
        return self._status == GameStatus.FINISHED

    @property
    def winner(self) -> Optional[Player]:
        return self._winner

    @property
    def current_player(self) -> Player:
        return self._players[self._current_idx]


if __name__ == "__main__":
    random.seed(42)

    print("=== Snake and Ladder Game ===\n")
    game = Game()
    game.add_player("Alice")
    game.add_player("Bob")
    game.add_player("Charlie")

    winner = game.play_full_game()

    print("\n=== Final Standings ===")
    for name, pos in game.get_standings():
        print(f"  {name}: position {pos}")

    print(f"\nTotal turns played: {len(game._history)}")
