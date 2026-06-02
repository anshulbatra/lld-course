"""
Flyweight Pattern
Share fine-grained objects to reduce memory usage when you have
a large number of similar objects.

Key distinction:
  Intrinsic state  — SHARED, stored in flyweight (font, color, texture)
  Extrinsic state  — UNIQUE, passed in by caller (position, id, name)
"""

import sys
from dataclasses import dataclass
from typing import Optional


# ─── Example: Text Editor Characters ─────────────────────────────────────────

@dataclass(frozen=True)
class CharacterStyle:
    """
    INTRINSIC state — shared across all characters with the same style.
    Frozen dataclass = hashable = can be used as dict key.
    """
    font_family: str
    font_size: int
    bold: bool
    italic: bool
    color: str


class CharacterStyleFactory:
    """Flyweight factory — returns existing style or creates new one."""

    _styles: dict[tuple, CharacterStyle] = {}

    @classmethod
    def get_style(
        cls,
        font_family: str = "Arial",
        font_size: int = 12,
        bold: bool = False,
        italic: bool = False,
        color: str = "black",
    ) -> CharacterStyle:
        key = (font_family, font_size, bold, italic, color)
        if key not in cls._styles:
            cls._styles[key] = CharacterStyle(*key)
            print(f"  [Factory] Created new style: {key}")
        return cls._styles[key]

    @classmethod
    def total_styles(cls) -> int:
        return len(cls._styles)


@dataclass
class Character:
    """
    EXTRINSIC state — unique per character instance.
    """
    char: str          # the actual character
    row: int           # position in document
    col: int
    style: CharacterStyle  # reference to flyweight


class TextDocument:
    def __init__(self):
        self._chars: list[Character] = []

    def add_character(
        self,
        char: str,
        row: int,
        col: int,
        font: str = "Arial",
        size: int = 12,
        bold: bool = False,
        italic: bool = False,
        color: str = "black",
    ) -> None:
        style = CharacterStyleFactory.get_style(font, size, bold, italic, color)
        self._chars.append(Character(char, row, col, style))

    def render(self) -> None:
        for c in self._chars[:5]:  # show first 5
            print(f"  '{c.char}' at ({c.row},{c.col}) — {c.style.font_family}/{c.style.font_size}")
        if len(self._chars) > 5:
            print(f"  ... ({len(self._chars) - 5} more characters)")

    def memory_report(self) -> None:
        total_chars = len(self._chars)
        unique_styles = CharacterStyleFactory.total_styles()
        print(f"\nDocument: {total_chars:,} characters, {unique_styles} unique styles")
        print(f"Without Flyweight: ~{total_chars * sys.getsizeof(CharacterStyle('Arial', 12, False, False, 'black')):,} bytes")
        style_size = unique_styles * sys.getsizeof(CharacterStyle('Arial', 12, False, False, 'black'))
        char_size = total_chars * (sys.getsizeof('A') + sys.getsizeof(0) * 2 + sys.getsizeof(None))
        print(f"With Flyweight:    ~{style_size + char_size:,} bytes (shared styles)")


# ─── Example 2: Game Trees (Forest) ──────────────────────────────────────────

@dataclass(frozen=True)
class TreeType:
    """Intrinsic state — shared by all trees of the same type."""
    name: str
    color: str
    texture: str  # imagine this is a large texture object

    def draw(self, x: int, y: int) -> None:
        print(f"  [{self.name}] Drawing at ({x},{y}) color={self.color}")


class TreeTypeFactory:
    _types: dict[str, TreeType] = {}

    @classmethod
    def get_tree_type(cls, name: str, color: str, texture: str) -> TreeType:
        key = name
        if key not in cls._types:
            cls._types[key] = TreeType(name, color, texture)
            print(f"  [TreeFactory] Created type: {name}")
        return cls._types[key]

    @classmethod
    def count(cls) -> int:
        return len(cls._types)


@dataclass
class Tree:
    """Extrinsic state — unique per tree instance."""
    x: int
    y: int
    tree_type: TreeType   # reference to flyweight

    def draw(self) -> None:
        self.tree_type.draw(self.x, self.y)


class Forest:
    def __init__(self):
        self._trees: list[Tree] = []

    def plant_tree(self, x: int, y: int, name: str, color: str, texture: str) -> None:
        tree_type = TreeTypeFactory.get_tree_type(name, color, texture)
        self._trees.append(Tree(x, y, tree_type))

    def draw(self) -> None:
        for tree in self._trees:
            tree.draw()

    def stats(self) -> None:
        print(f"\nForest: {len(self._trees):,} trees, {TreeTypeFactory.count()} unique types")
        # Without flyweight: len(trees) × large TreeType objects
        # With flyweight: TreeTypeFactory.count() × TreeType + len(trees) × (x, y, ref)


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Flyweight: Text Editor ===")
    doc = TextDocument()

    # Simulate a paragraph with a few styles
    text = "Hello, World! This is bold text and this is italic."
    print("Adding characters (styles created only once per unique style):")
    for i, char in enumerate(text):
        if i < 13:  # "Hello, World!"
            doc.add_character(char, 0, i, "Arial", 12, color="black")
        elif i < 22:  # " This is "
            doc.add_character(char, 0, i, "Arial", 12, color="black")
        elif i < 31:  # "bold text"
            doc.add_character(char, 0, i, "Arial", 12, bold=True, color="black")
        else:
            doc.add_character(char, 0, i, "Arial", 12, italic=True, color="blue")

    doc.render()
    doc.memory_report()

    print("\n=== Flyweight: Forest ===")
    import random
    random.seed(42)

    forest = Forest()
    tree_types = [
        ("Oak", "dark-green", "oak_texture.png"),
        ("Pine", "green", "pine_texture.png"),
        ("Birch", "light-green", "birch_texture.png"),
        ("Maple", "red-orange", "maple_texture.png"),
    ]

    print("Planting 20 trees (only 4 unique types):")
    for _ in range(20):
        name, color, texture = random.choice(tree_types)
        forest.plant_tree(random.randint(0, 100), random.randint(0, 100), name, color, texture)

    forest.draw()
    forest.stats()
