"""Mediator, Memento, Iterator, Visitor — combined for brevity."""

from abc import ABC, abstractmethod
from typing import Optional
import copy


# ════════════════════════════════════════════════════════════════════
# MEDIATOR
# Defines how objects interact — reduces direct coupling between them.
# ════════════════════════════════════════════════════════════════════

class ChatMediator(ABC):
    @abstractmethod
    def send_message(self, message: str, sender: "ChatUser") -> None: ...

    @abstractmethod
    def add_user(self, user: "ChatUser") -> None: ...


class ChatUser:
    def __init__(self, name: str, mediator: ChatMediator):
        self.name = name
        self._mediator = mediator
        self._messages: list[str] = []
        mediator.add_user(self)

    def send(self, message: str) -> None:
        print(f"[{self.name}] sends: {message}")
        self._mediator.send_message(message, self)

    def receive(self, message: str, sender: "ChatUser") -> None:
        entry = f"[{sender.name} → {self.name}]: {message}"
        self._messages.append(entry)
        print(f"  {entry}")

    def history(self) -> list[str]:
        return list(self._messages)


class ChatRoom(ChatMediator):
    def __init__(self, name: str):
        self.name = name
        self._users: list[ChatUser] = []

    def add_user(self, user: ChatUser) -> None:
        self._users.append(user)
        print(f"[{self.name}] {user.name} joined")

    def send_message(self, message: str, sender: ChatUser) -> None:
        for user in self._users:
            if user is not sender:
                user.receive(message, sender)


# ════════════════════════════════════════════════════════════════════
# MEMENTO
# Capture and restore object state — enables undo.
# ════════════════════════════════════════════════════════════════════

class TextEditorMemento:
    """Stores editor state snapshot — opaque to external code."""

    def __init__(self, text: str, cursor: int):
        self._text = text
        self._cursor = cursor

    def get_state(self) -> tuple[str, int]:
        return self._text, self._cursor


class TextEditorWithHistory:
    def __init__(self):
        self._text = ""
        self._cursor = 0

    def type(self, text: str) -> None:
        self._text = self._text[:self._cursor] + text + self._text[self._cursor:]
        self._cursor += len(text)

    def delete(self, n: int = 1) -> None:
        if self._cursor >= n:
            self._text = self._text[:self._cursor - n] + self._text[self._cursor:]
            self._cursor -= n

    def save(self) -> TextEditorMemento:
        return TextEditorMemento(self._text, self._cursor)

    def restore(self, memento: TextEditorMemento) -> None:
        self._text, self._cursor = memento.get_state()

    @property
    def text(self) -> str:
        return self._text


class EditorHistory:
    def __init__(self, max_history: int = 20):
        self._history: list[TextEditorMemento] = []
        self._max = max_history

    def push(self, memento: TextEditorMemento) -> None:
        self._history.append(memento)
        if len(self._history) > self._max:
            self._history.pop(0)

    def pop(self) -> Optional[TextEditorMemento]:
        return self._history.pop() if self._history else None

    def has_history(self) -> bool:
        return len(self._history) > 0


# ════════════════════════════════════════════════════════════════════
# ITERATOR
# Sequential access to elements without exposing underlying structure.
# Python has this built-in via __iter__ and __next__.
# ════════════════════════════════════════════════════════════════════

class NumberRange:
    """Custom iterator over a range of numbers."""

    def __init__(self, start: int, end: int, step: int = 1):
        self._start = start
        self._end = end
        self._step = step

    def __iter__(self) -> "NumberRangeIterator":
        return NumberRangeIterator(self._start, self._end, self._step)


class NumberRangeIterator:
    def __init__(self, start: int, end: int, step: int):
        self._current = start
        self._end = end
        self._step = step

    def __next__(self) -> int:
        if self._current > self._end:
            raise StopIteration
        value = self._current
        self._current += self._step
        return value

    def __iter__(self) -> "NumberRangeIterator":
        return self


class BinaryTreeNode:
    def __init__(self, value: int):
        self.value = value
        self.left: Optional["BinaryTreeNode"] = None
        self.right: Optional["BinaryTreeNode"] = None

    def __iter__(self):
        """In-order traversal as an iterator."""
        if self.left:
            yield from self.left
        yield self.value
        if self.right:
            yield from self.right


# ════════════════════════════════════════════════════════════════════
# VISITOR
# Add operations to objects without changing their classes.
# ════════════════════════════════════════════════════════════════════

class ShapeVisitor(ABC):
    @abstractmethod
    def visit_circle(self, circle: "VisitableCircle") -> None: ...

    @abstractmethod
    def visit_rectangle(self, rect: "VisitableRectangle") -> None: ...

    @abstractmethod
    def visit_triangle(self, tri: "VisitableTriangle") -> None: ...


class VisitableShape(ABC):
    @abstractmethod
    def accept(self, visitor: ShapeVisitor) -> None: ...


class VisitableCircle(VisitableShape):
    def __init__(self, radius: float):
        self.radius = radius

    def accept(self, visitor: ShapeVisitor) -> None:
        visitor.visit_circle(self)


class VisitableRectangle(VisitableShape):
    def __init__(self, width: float, height: float):
        self.width = width
        self.height = height

    def accept(self, visitor: ShapeVisitor) -> None:
        visitor.visit_rectangle(self)


class VisitableTriangle(VisitableShape):
    def __init__(self, base: float, height: float):
        self.base = base
        self.height = height

    def accept(self, visitor: ShapeVisitor) -> None:
        visitor.visit_triangle(self)


import math

class AreaCalculatorVisitor(ShapeVisitor):
    def __init__(self):
        self.total_area = 0.0

    def visit_circle(self, circle: VisitableCircle) -> None:
        area = math.pi * circle.radius ** 2
        self.total_area += area
        print(f"  Circle area: {area:.2f}")

    def visit_rectangle(self, rect: VisitableRectangle) -> None:
        area = rect.width * rect.height
        self.total_area += area
        print(f"  Rectangle area: {area:.2f}")

    def visit_triangle(self, tri: VisitableTriangle) -> None:
        area = 0.5 * tri.base * tri.height
        self.total_area += area
        print(f"  Triangle area: {area:.2f}")


class SVGExportVisitor(ShapeVisitor):
    def __init__(self):
        self._elements: list[str] = []

    def visit_circle(self, circle: VisitableCircle) -> None:
        self._elements.append(f'<circle r="{circle.radius}"/>')

    def visit_rectangle(self, rect: VisitableRectangle) -> None:
        self._elements.append(f'<rect width="{rect.width}" height="{rect.height}"/>')

    def visit_triangle(self, tri: VisitableTriangle) -> None:
        self._elements.append(f'<!-- triangle base={tri.base} height={tri.height} -->')

    def get_svg(self) -> str:
        return "<svg>" + "".join(self._elements) + "</svg>"


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Mediator: Chat Room ===")
    room = ChatRoom("Engineering")
    alice = ChatUser("Alice", room)
    bob = ChatUser("Bob", room)
    carol = ChatUser("Carol", room)

    alice.send("Hello everyone!")
    bob.send("Hey Alice!")
    print(f"Carol's messages: {carol.history()}")

    print("\n=== Memento: Text Editor Undo ===")
    editor = TextEditorWithHistory()
    history = EditorHistory()

    history.push(editor.save())
    editor.type("Hello")
    history.push(editor.save())
    editor.type(" World")
    history.push(editor.save())
    editor.type("!!!")

    print(f"Current: '{editor.text}'")
    state = history.pop()
    if state:
        editor.restore(state)
    print(f"After undo: '{editor.text}'")
    state = history.pop()
    if state:
        editor.restore(state)
    print(f"After undo: '{editor.text}'")

    print("\n=== Iterator: Binary Tree (in-order) ===")
    root = BinaryTreeNode(4)
    root.left = BinaryTreeNode(2)
    root.right = BinaryTreeNode(6)
    root.left.left = BinaryTreeNode(1)
    root.left.right = BinaryTreeNode(3)
    root.right.left = BinaryTreeNode(5)
    root.right.right = BinaryTreeNode(7)

    print(f"In-order traversal: {list(root)}")

    print("\n=== Visitor: Shape Operations ===")
    shapes: list[VisitableShape] = [
        VisitableCircle(5),
        VisitableRectangle(4, 6),
        VisitableTriangle(3, 8),
    ]

    area_calc = AreaCalculatorVisitor()
    for shape in shapes:
        shape.accept(area_calc)
    print(f"Total area: {area_calc.total_area:.2f}")

    svg_export = SVGExportVisitor()
    for shape in shapes:
        shape.accept(svg_export)
    print(f"SVG: {svg_export.get_svg()}")
