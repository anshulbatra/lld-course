# LLD Problem: Chess Game

**Difficulty:** Medium  
**Patterns used:** Factory, Strategy (move validation), Command (move history/undo)

---

## Problem Statement

Design a Chess game that supports:
1. 8x8 board with all standard pieces
2. Turn-based play (White and Black)
3. Legal move validation for each piece type
4. Check detection
5. Move history (support undo)
6. Game end detection (checkmate, stalemate, resignation)

---

## Class Diagram

```
ChessGame
│ - board: Board
│ - white_player: Player
│ - black_player: Player
│ - current_turn: Color
│ - move_history: list[Move]
│ + make_move(src, dst)
│ + undo_move()
│ + is_check()
│ + is_checkmate()

Board
│ - squares: 8×8 grid
│ + get_piece(pos)
│ + set_piece(pos, piece)
│ + is_valid_pos(pos)

Piece (abstract)
│ + color: Color
│ + position: Position
│ + get_valid_moves(board): list[Position]
│
├── King
├── Queen
├── Rook
├── Bishop
├── Knight
└── Pawn

Player
│ - name: str
│ - color: Color
│ - captured_pieces: list[Piece]

Move
│ - piece, from_pos, to_pos
│ - captured_piece (if any)
│ - is_castling, is_en_passant

Position
│ - row: int (0-7)
│ - col: int (0-7)
│ + from_notation("e4")
│ + to_notation()
```

---

## Solution

See `solution.py`
