# LLD Problem: Snake and Ladder

**Difficulty:** Medium  
**Patterns used:** Observer, Factory, Command

---

## Class Diagram

```
Game
│ - board: Board
│ - players: list[Player]
│ - dice: Dice
│ - current_player_index: int
│ - status: GameStatus
│ + add_player(name)
│ + play_turn()
│ + is_over()

Board (100 squares)
│ - snakes: dict[int, int]  {head → tail}
│ - ladders: dict[int, int] {bottom → top}
│ + get_destination(position, roll) → int

Player
│ - name: str
│ - position: int  (0 = start, 100 = win)

Dice
│ + roll() → int (1-6)
```

---

## Solution

See `solution.py`
