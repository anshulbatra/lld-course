"""
Command Pattern
Encapsulate a request as an object.
This enables: undo/redo, request queuing, logging, transactions.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional
from collections import deque


# ─── Command Interface ────────────────────────────────────────────────────────

class Command(ABC):
    @abstractmethod
    def execute(self) -> None: ...

    @abstractmethod
    def undo(self) -> None: ...

    @property
    def description(self) -> str:
        return self.__class__.__name__


# ─── Receivers ────────────────────────────────────────────────────────────────

class TextEditor:
    def __init__(self):
        self._text = ""
        self._cursor = 0

    def insert_text(self, text: str, position: int) -> None:
        self._text = self._text[:position] + text + self._text[position:]
        self._cursor = position + len(text)

    def delete_text(self, position: int, length: int) -> str:
        deleted = self._text[position:position + length]
        self._text = self._text[:position] + self._text[position + length:]
        self._cursor = position
        return deleted

    def replace_text(self, position: int, length: int, new_text: str) -> str:
        old = self._text[position:position + length]
        self._text = self._text[:position] + new_text + self._text[position + length:]
        return old

    @property
    def text(self) -> str:
        return self._text

    @property
    def cursor(self) -> int:
        return self._cursor


# ─── Concrete Commands ────────────────────────────────────────────────────────

class InsertTextCommand(Command):
    def __init__(self, editor: TextEditor, text: str, position: int):
        self._editor = editor
        self._text = text
        self._position = position

    def execute(self) -> None:
        self._editor.insert_text(self._text, self._position)

    def undo(self) -> None:
        self._editor.delete_text(self._position, len(self._text))

    @property
    def description(self) -> str:
        return f"Insert '{self._text}' at {self._position}"


class DeleteTextCommand(Command):
    def __init__(self, editor: TextEditor, position: int, length: int):
        self._editor = editor
        self._position = position
        self._length = length
        self._deleted_text = ""

    def execute(self) -> None:
        self._deleted_text = self._editor.delete_text(self._position, self._length)

    def undo(self) -> None:
        self._editor.insert_text(self._deleted_text, self._position)

    @property
    def description(self) -> str:
        return f"Delete {self._length} chars at {self._position}"


class ReplaceTextCommand(Command):
    def __init__(self, editor: TextEditor, position: int, length: int, new_text: str):
        self._editor = editor
        self._position = position
        self._length = length
        self._new_text = new_text
        self._old_text = ""

    def execute(self) -> None:
        self._old_text = self._editor.replace_text(self._position, self._length, self._new_text)

    def undo(self) -> None:
        self._editor.replace_text(self._position, len(self._new_text), self._old_text)

    @property
    def description(self) -> str:
        return f"Replace {self._length} chars with '{self._new_text}'"


# ─── Invoker: Command History (undo/redo stack) ───────────────────────────────

class CommandHistory:
    def __init__(self, max_history: int = 50):
        self._undo_stack: list[Command] = []
        self._redo_stack: list[Command] = []
        self._max = max_history

    def execute(self, command: Command) -> None:
        command.execute()
        self._undo_stack.append(command)
        self._redo_stack.clear()  # new action clears redo history
        if len(self._undo_stack) > self._max:
            self._undo_stack.pop(0)
        print(f"  [CMD] {command.description}")

    def undo(self) -> None:
        if not self._undo_stack:
            print("  [CMD] Nothing to undo")
            return
        command = self._undo_stack.pop()
        command.undo()
        self._redo_stack.append(command)
        print(f"  [UNDO] {command.description}")

    def redo(self) -> None:
        if not self._redo_stack:
            print("  [CMD] Nothing to redo")
            return
        command = self._redo_stack.pop()
        command.execute()
        self._undo_stack.append(command)
        print(f"  [REDO] {command.description}")

    def can_undo(self) -> bool:
        return len(self._undo_stack) > 0

    def can_redo(self) -> bool:
        return len(self._redo_stack) > 0


# ─── Command Queue: async task processing ────────────────────────────────────

class TaskCommand(Command):
    def __init__(self, task_name: str, payload: dict):
        self._task_name = task_name
        self._payload = payload
        self._executed = False

    def execute(self) -> None:
        print(f"  [Task:{self._task_name}] Processing {self._payload}")
        self._executed = True

    def undo(self) -> None:
        print(f"  [Task:{self._task_name}] Reverting {self._payload}")
        self._executed = False

    @property
    def description(self) -> str:
        return f"Task({self._task_name})"


class CommandQueue:
    """Decouple producers and consumers via command queue."""

    def __init__(self):
        self._queue: deque[Command] = deque()

    def enqueue(self, command: Command) -> None:
        self._queue.append(command)
        print(f"  [Queue] Enqueued: {command.description}")

    def process_all(self) -> int:
        processed = 0
        while self._queue:
            command = self._queue.popleft()
            command.execute()
            processed += 1
        return processed

    def process_next(self) -> Optional[Command]:
        if not self._queue:
            return None
        command = self._queue.popleft()
        command.execute()
        return command

    def size(self) -> int:
        return len(self._queue)


# ─── Macro Command (composite command) ────────────────────────────────────────

class MacroCommand(Command):
    """Execute multiple commands as one atomic operation."""

    def __init__(self, name: str, commands: list[Command]):
        self._name = name
        self._commands = commands

    def execute(self) -> None:
        for cmd in self._commands:
            cmd.execute()

    def undo(self) -> None:
        for cmd in reversed(self._commands):
            cmd.undo()

    @property
    def description(self) -> str:
        return f"Macro({self._name})"


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Command: Text Editor with Undo/Redo ===")
    editor = TextEditor()
    history = CommandHistory()

    history.execute(InsertTextCommand(editor, "Hello", 0))
    print(f"Text: '{editor.text}'")

    history.execute(InsertTextCommand(editor, " World", 5))
    print(f"Text: '{editor.text}'")

    history.execute(ReplaceTextCommand(editor, 6, 5, "Python"))
    print(f"Text: '{editor.text}'")

    print("\nUndo 2 times:")
    history.undo()
    print(f"Text: '{editor.text}'")
    history.undo()
    print(f"Text: '{editor.text}'")

    print("\nRedo:")
    history.redo()
    print(f"Text: '{editor.text}'")

    print("\n=== Command Queue ===")
    queue = CommandQueue()
    queue.enqueue(TaskCommand("SendEmail", {"to": "alice@example.com"}))
    queue.enqueue(TaskCommand("ResizeImage", {"file": "photo.jpg", "width": 800}))
    queue.enqueue(TaskCommand("GeneratePDF", {"template": "invoice"}))
    print(f"Queue size: {queue.size()}")
    processed = queue.process_all()
    print(f"Processed: {processed} tasks")

    print("\n=== Macro Command ===")
    editor2 = TextEditor()
    macro = MacroCommand("Bold Header", [
        InsertTextCommand(editor2, "# Title\n", 0),
        InsertTextCommand(editor2, "Description text here.", 9),
    ])
    history2 = CommandHistory()
    history2.execute(macro)
    print(f"After macro: '{editor2.text}'")
    history2.undo()
    print(f"After undo macro: '{editor2.text}'")
