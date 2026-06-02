"""
Chess Game — Complete LLD Solution

Patterns: Factory (piece creation), Command (move history/undo),
          Strategy (move validation per piece type)
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum, auto
from typing import Optional


# ─── Enums ────────────────────────────────────────────────────────────────────

class Color(Enum):
    WHITE = "white"
    BLACK = "black"

    def opponent(self) -> "Color":
        return Color.BLACK if self == Color.WHITE else Color.WHITE


class GameStatus(Enum):
    ACTIVE = auto()
    CHECK = auto()
    CHECKMATE = auto()
    STALEMATE = auto()
    RESIGNED = auto()


# ─── Position ─────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Position:
    row: int  # 0-7, 0 = rank 1
    col: int  # 0-7, 0 = file a

    def is_valid(self) -> bool:
        return 0 <= self.row <= 7 and 0 <= self.col <= 7

    def __add__(self, other: tuple[int, int]) -> "Position":
        return Position(self.row + other[0], self.col + other[1])

    def to_notation(self) -> str:
        return f"{chr(ord('a') + self.col)}{self.row + 1}"

    @classmethod
    def from_notation(cls, notation: str) -> "Position":
        col = ord(notation[0].lower()) - ord('a')
        row = int(notation[1]) - 1
        return cls(row, col)

    def __repr__(self) -> str:
        return self.to_notation()


# ─── Pieces ───────────────────────────────────────────────────────────────────

class Piece(ABC):
    def __init__(self, color: Color, position: Position):
        self.color = color
        self.position = position
        self.has_moved = False

    @abstractmethod
    def get_moves(self, board: "Board") -> list[Position]:
        """Return all squares this piece can potentially move to (ignoring check)."""
        ...

    @property
    @abstractmethod
    def symbol(self) -> str: ...

    def _slide_moves(self, board: "Board", directions: list[tuple[int, int]]) -> list[Position]:
        """For sliding pieces (rook, bishop, queen)."""
        moves = []
        for dr, dc in directions:
            pos = self.position + (dr, dc)
            while pos.is_valid():
                piece_at = board.get_piece(pos)
                if piece_at is None:
                    moves.append(pos)
                elif piece_at.color != self.color:
                    moves.append(pos)
                    break
                else:
                    break
                pos = pos + (dr, dc)
        return moves

    def __repr__(self) -> str:
        color = "W" if self.color == Color.WHITE else "B"
        return f"{color}{self.symbol}@{self.position}"


class King(Piece):
    @property
    def symbol(self) -> str:
        return "K"

    def get_moves(self, board: "Board") -> list[Position]:
        directions = [(-1, -1), (-1, 0), (-1, 1), (0, -1),
                      (0, 1), (1, -1), (1, 0), (1, 1)]
        moves = []
        for dr, dc in directions:
            pos = self.position + (dr, dc)
            if pos.is_valid():
                piece = board.get_piece(pos)
                if piece is None or piece.color != self.color:
                    moves.append(pos)
        return moves


class Queen(Piece):
    @property
    def symbol(self) -> str:
        return "Q"

    def get_moves(self, board: "Board") -> list[Position]:
        directions = [(-1, -1), (-1, 0), (-1, 1), (0, -1),
                      (0, 1), (1, -1), (1, 0), (1, 1)]
        return self._slide_moves(board, directions)


class Rook(Piece):
    @property
    def symbol(self) -> str:
        return "R"

    def get_moves(self, board: "Board") -> list[Position]:
        return self._slide_moves(board, [(-1, 0), (1, 0), (0, -1), (0, 1)])


class Bishop(Piece):
    @property
    def symbol(self) -> str:
        return "B"

    def get_moves(self, board: "Board") -> list[Position]:
        return self._slide_moves(board, [(-1, -1), (-1, 1), (1, -1), (1, 1)])


class Knight(Piece):
    @property
    def symbol(self) -> str:
        return "N"

    def get_moves(self, board: "Board") -> list[Position]:
        offsets = [(-2, -1), (-2, 1), (-1, -2), (-1, 2),
                   (1, -2), (1, 2), (2, -1), (2, 1)]
        moves = []
        for dr, dc in offsets:
            pos = self.position + (dr, dc)
            if pos.is_valid():
                piece = board.get_piece(pos)
                if piece is None or piece.color != self.color:
                    moves.append(pos)
        return moves


class Pawn(Piece):
    @property
    def symbol(self) -> str:
        return "P"

    def get_moves(self, board: "Board") -> list[Position]:
        moves = []
        direction = 1 if self.color == Color.WHITE else -1
        row, col = self.position.row, self.position.col

        # Single step
        forward = Position(row + direction, col)
        if forward.is_valid() and board.get_piece(forward) is None:
            moves.append(forward)
            # Double step from starting position
            start_row = 1 if self.color == Color.WHITE else 6
            if row == start_row:
                double = Position(row + 2 * direction, col)
                if double.is_valid() and board.get_piece(double) is None:
                    moves.append(double)

        # Captures
        for dc in [-1, 1]:
            capture = Position(row + direction, col + dc)
            if capture.is_valid():
                piece = board.get_piece(capture)
                if piece and piece.color != self.color:
                    moves.append(capture)

        return moves


# ─── Piece Factory ────────────────────────────────────────────────────────────

class PieceFactory:
    @staticmethod
    def create(piece_type: str, color: Color, position: Position) -> Piece:
        pieces = {
            "K": King, "Q": Queen, "R": Rook,
            "B": Bishop, "N": Knight, "P": Pawn,
        }
        klass = pieces.get(piece_type.upper())
        if not klass:
            raise ValueError(f"Unknown piece type: {piece_type}")
        return klass(color, position)


# ─── Move (Command) ───────────────────────────────────────────────────────────

@dataclass
class Move:
    piece: Piece
    from_pos: Position
    to_pos: Position
    captured_piece: Optional[Piece] = None

    def __repr__(self) -> str:
        capture = f" x{self.captured_piece}" if self.captured_piece else ""
        return f"{self.piece.symbol}{self.from_pos}→{self.to_pos}{capture}"


# ─── Board ────────────────────────────────────────────────────────────────────

class Board:
    def __init__(self):
        self._grid: list[list[Optional[Piece]]] = [
            [None] * 8 for _ in range(8)
        ]

    def get_piece(self, pos: Position) -> Optional[Piece]:
        if not pos.is_valid():
            return None
        return self._grid[pos.row][pos.col]

    def set_piece(self, pos: Position, piece: Optional[Piece]) -> None:
        self._grid[pos.row][pos.col] = piece
        if piece:
            piece.position = pos

    def remove_piece(self, pos: Position) -> Optional[Piece]:
        piece = self.get_piece(pos)
        self._grid[pos.row][pos.col] = None
        return piece

    def find_king(self, color: Color) -> Optional[Position]:
        for row in range(8):
            for col in range(8):
                pos = Position(row, col)
                piece = self.get_piece(pos)
                if piece and isinstance(piece, King) and piece.color == color:
                    return pos
        return None

    def get_all_pieces(self, color: Color) -> list[Piece]:
        pieces = []
        for row in range(8):
            for col in range(8):
                piece = self.get_piece(Position(row, col))
                if piece and piece.color == color:
                    pieces.append(piece)
        return pieces

    def is_in_check(self, color: Color) -> bool:
        king_pos = self.find_king(color)
        if not king_pos:
            return False
        opponent = color.opponent()
        for piece in self.get_all_pieces(opponent):
            if king_pos in piece.get_moves(self):
                return True
        return False

    def display(self) -> None:
        print("  a b c d e f g h")
        for row in range(7, -1, -1):
            rank = row + 1
            row_str = f"{rank} "
            for col in range(8):
                piece = self._grid[row][col]
                if piece is None:
                    row_str += ". "
                else:
                    sym = piece.symbol
                    row_str += (sym.upper() if piece.color == Color.WHITE else sym.lower()) + " "
            print(row_str)


# ─── Player ───────────────────────────────────────────────────────────────────

class Player:
    def __init__(self, name: str, color: Color):
        self.name = name
        self.color = color
        self.captured_pieces: list[Piece] = []

    def __repr__(self) -> str:
        return f"Player({self.name}, {self.color.value})"


# ─── Chess Game ───────────────────────────────────────────────────────────────

class ChessGame:
    def __init__(self, white_name: str, black_name: str):
        self.white = Player(white_name, Color.WHITE)
        self.black = Player(black_name, Color.BLACK)
        self.board = Board()
        self._current_turn = Color.WHITE
        self._move_history: list[Move] = []
        self._status = GameStatus.ACTIVE
        self._setup_board()

    def _setup_board(self) -> None:
        back_row = ["R", "N", "B", "Q", "K", "B", "N", "R"]
        for col, piece_type in enumerate(back_row):
            self.board.set_piece(
                Position(0, col),
                PieceFactory.create(piece_type, Color.WHITE, Position(0, col))
            )
            self.board.set_piece(
                Position(7, col),
                PieceFactory.create(piece_type, Color.BLACK, Position(7, col))
            )
        for col in range(8):
            self.board.set_piece(
                Position(1, col),
                PieceFactory.create("P", Color.WHITE, Position(1, col))
            )
            self.board.set_piece(
                Position(6, col),
                PieceFactory.create("P", Color.BLACK, Position(6, col))
            )

    def make_move(self, from_notation: str, to_notation: str) -> bool:
        if self._status != GameStatus.ACTIVE and self._status != GameStatus.CHECK:
            print(f"  Game is over: {self._status.name}")
            return False

        from_pos = Position.from_notation(from_notation)
        to_pos = Position.from_notation(to_notation)

        piece = self.board.get_piece(from_pos)
        if not piece:
            print(f"  No piece at {from_notation}")
            return False
        if piece.color != self._current_turn:
            print(f"  Not {piece.color.value}'s turn")
            return False

        valid_moves = self._get_legal_moves(piece)
        if to_pos not in valid_moves:
            print(f"  Illegal move: {from_notation} → {to_notation}")
            return False

        captured = self.board.get_piece(to_pos)
        self.board.remove_piece(from_pos)
        self.board.set_piece(to_pos, piece)
        piece.has_moved = True

        move = Move(piece, from_pos, to_pos, captured)
        self._move_history.append(move)

        if captured:
            player = self.white if piece.color == Color.WHITE else self.black
            player.captured_pieces.append(captured)

        print(f"  {self._current_turn.value.capitalize()} plays: {move}")

        self._current_turn = self._current_turn.opponent()
        self._update_status()
        return True

    def _get_legal_moves(self, piece: Piece) -> list[Position]:
        """Filter moves that would leave own king in check."""
        pseudo_moves = piece.get_moves(self.board)
        legal = []
        for move_pos in pseudo_moves:
            if self._is_legal_move(piece, move_pos):
                legal.append(move_pos)
        return legal

    def _is_legal_move(self, piece: Piece, to_pos: Position) -> bool:
        """Simulate move and check if own king is in check."""
        captured = self.board.get_piece(to_pos)
        from_pos = piece.position

        self.board.remove_piece(from_pos)
        self.board.set_piece(to_pos, piece)

        in_check = self.board.is_in_check(piece.color)

        self.board.remove_piece(to_pos)
        self.board.set_piece(from_pos, piece)
        if captured:
            self.board.set_piece(to_pos, captured)

        return not in_check

    def undo_move(self) -> bool:
        if not self._move_history:
            print("  No moves to undo")
            return False
        move = self._move_history.pop()
        self.board.set_piece(move.from_pos, move.piece)
        self.board.remove_piece(move.to_pos)
        if move.captured_piece:
            self.board.set_piece(move.to_pos, move.captured_piece)
        self._current_turn = move.piece.color
        self._status = GameStatus.ACTIVE
        print(f"  Undone: {move}")
        return True

    def _update_status(self) -> None:
        if self.board.is_in_check(self._current_turn):
            all_legal_moves = self._get_all_legal_moves(self._current_turn)
            if not all_legal_moves:
                self._status = GameStatus.CHECKMATE
                winner = self._current_turn.opponent()
                print(f"  CHECKMATE! {winner.value.capitalize()} wins!")
            else:
                self._status = GameStatus.CHECK
                print(f"  CHECK! {self._current_turn.value.capitalize()} is in check.")
        else:
            all_legal_moves = self._get_all_legal_moves(self._current_turn)
            if not all_legal_moves:
                self._status = GameStatus.STALEMATE
                print("  STALEMATE! Draw.")
            else:
                self._status = GameStatus.ACTIVE

    def _get_all_legal_moves(self, color: Color) -> list[tuple]:
        moves = []
        for piece in self.board.get_all_pieces(color):
            for pos in self._get_legal_moves(piece):
                moves.append((piece, pos))
        return moves

    def resign(self, color: Color) -> None:
        self._status = GameStatus.RESIGNED
        winner = color.opponent()
        print(f"  {color.value.capitalize()} resigns. {winner.value.capitalize()} wins!")

    @property
    def status(self) -> GameStatus:
        return self._status

    @property
    def current_turn(self) -> Color:
        return self._current_turn

    def get_move_history(self) -> list[str]:
        return [str(m) for m in self._move_history]


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    game = ChessGame("Alice", "Bob")

    print("=== Initial Board ===")
    game.board.display()

    print("\n=== Playing Moves ===")
    game.make_move("e2", "e4")   # White pawn
    game.make_move("e7", "e5")   # Black pawn
    game.make_move("d1", "h5")   # White queen
    game.make_move("b8", "c6")   # Black knight
    game.make_move("f1", "c4")   # White bishop
    game.make_move("a7", "a6")   # Black pawn
    game.make_move("h5", "f7")   # Scholar's mate!

    print(f"\nGame status: {game.status.name}")
    print(f"Move history: {game.get_move_history()}")

    print("\n=== Undo Last Move ===")
    game.undo_move()
    print(f"Status after undo: {game.status.name}")
    print(f"Turn: {game.current_turn.value}")
