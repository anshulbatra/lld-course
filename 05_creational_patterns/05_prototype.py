"""
Prototype Pattern
Create new objects by cloning an existing prototype.

Use when:
  - Object creation is expensive (DB query, network call, file parse)
  - You need many similar objects with small variations
  - You want to avoid subclassing for each configuration
"""

from __future__ import annotations
import copy
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


# ─── Basic Prototype ──────────────────────────────────────────────────────────

class Prototype(ABC):
    @abstractmethod
    def clone(self) -> "Prototype": ...


@dataclass
class GameCharacter(Prototype):
    name: str
    character_class: str
    level: int
    health: int
    attack: int
    defense: int
    skills: list[str] = field(default_factory=list)
    equipment: dict[str, str] = field(default_factory=dict)

    def clone(self) -> "GameCharacter":
        return copy.deepcopy(self)  # deep copy — new lists/dicts, no shared state

    def __str__(self) -> str:
        return (
            f"{self.name} ({self.character_class} Lv.{self.level}) "
            f"HP:{self.health} ATK:{self.attack} DEF:{self.defense}"
        )


# ─── Prototype Registry ───────────────────────────────────────────────────────

class PrototypeRegistry:
    """
    Store pre-configured prototypes.
    Cloning is cheap — creation was expensive.
    """

    def __init__(self):
        self._prototypes: dict[str, Prototype] = {}

    def register(self, name: str, prototype: Prototype) -> None:
        self._prototypes[name] = prototype
        print(f"Registered prototype: {name!r}")

    def clone(self, name: str) -> Prototype:
        proto = self._prototypes.get(name)
        if not proto:
            raise KeyError(f"No prototype registered as {name!r}")
        return proto.clone()

    def list_prototypes(self) -> list[str]:
        return list(self._prototypes.keys())


# ─── Real-world: Document Templates ──────────────────────────────────────────

@dataclass
class DocumentStyle:
    font_family: str
    font_size: int
    line_spacing: float
    margins: dict[str, int]  # top, bottom, left, right in mm

    def clone(self) -> "DocumentStyle":
        return copy.deepcopy(self)


@dataclass
class Document:
    title: str
    content: str
    style: DocumentStyle
    metadata: dict[str, Any] = field(default_factory=dict)

    def clone(self) -> "Document":
        cloned = copy.deepcopy(self)
        cloned.title = f"Copy of {self.title}"
        return cloned

    def with_title(self, title: str) -> "Document":
        """Clone and set new title — fluent interface."""
        cloned = self.clone()
        cloned.title = title
        return cloned

    def with_content(self, content: str) -> "Document":
        cloned = self.clone()
        cloned.content = content
        return cloned

    def __str__(self) -> str:
        return (
            f'Document("{self.title}", '
            f'font={self.style.font_family}/{self.style.font_size}pt, '
            f'content={len(self.content)} chars)'
        )


# ─── Shallow vs Deep Copy ─────────────────────────────────────────────────────

class ShallowVsDeep:
    """Demonstrates why deep copy matters for Prototype pattern."""

    def __init__(self, name: str, items: list[str]):
        self.name = name
        self.items = items  # mutable — must deep copy!

    def shallow_clone(self) -> "ShallowVsDeep":
        new = ShallowVsDeep(self.name, self.items)  # same list reference!
        return new

    def deep_clone(self) -> "ShallowVsDeep":
        return copy.deepcopy(self)  # new independent list


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Game Character Prototype ===")

    # Create once (expensive — imagine loading from DB)
    warrior_template = GameCharacter(
        name="Warrior",
        character_class="Warrior",
        level=1,
        health=200,
        attack=50,
        defense=60,
        skills=["Slash", "Shield Block"],
        equipment={"weapon": "Sword", "armor": "Plate"},
    )

    # Clone cheaply for each new player character
    player1 = warrior_template.clone()
    player1.name = "Aragorn"
    player1.level = 10
    player1.skills.append("Charge")

    player2 = warrior_template.clone()
    player2.name = "Boromir"
    player2.equipment["weapon"] = "Great Axe"

    print(f"Template: {warrior_template}")
    print(f"Player1:  {player1}")
    print(f"Player2:  {player2}")
    print(f"Template skills unchanged: {warrior_template.skills}")  # still just 2

    print("\n=== Prototype Registry ===")
    registry = PrototypeRegistry()

    mage = GameCharacter("Mage", "Mage", 1, 100, 80, 20, ["Fireball", "Frost"])
    archer = GameCharacter("Archer", "Archer", 1, 150, 65, 40, ["Arrow Rain"])

    registry.register("warrior", warrior_template)
    registry.register("mage", mage)
    registry.register("archer", archer)

    print(f"Available prototypes: {registry.list_prototypes()}")

    new_mage = registry.clone("mage")
    new_mage.name = "Gandalf"
    new_mage.level = 20
    print(f"New mage: {new_mage}")

    print("\n=== Document Templates ===")
    report_style = DocumentStyle(
        font_family="Times New Roman",
        font_size=12,
        line_spacing=1.5,
        margins={"top": 25, "bottom": 25, "left": 30, "right": 30},
    )

    report_template = Document(
        title="Monthly Report Template",
        content="[Header]\n[Executive Summary]\n[Details]\n[Conclusion]",
        style=report_style,
        metadata={"author": "System", "department": "Finance"},
    )

    jan_report = (
        report_template
        .with_title("January 2025 Report")
        .with_content("January financial results...")
    )

    feb_report = (
        report_template
        .with_title("February 2025 Report")
        .with_content("February financial results...")
    )

    print(f"Template: {report_template}")
    print(f"Jan:      {jan_report}")
    print(f"Feb:      {feb_report}")

    print("\n=== Shallow vs Deep Copy ===")
    original = ShallowVsDeep("original", ["a", "b", "c"])

    shallow = original.shallow_clone()
    deep = original.deep_clone()

    shallow.items.append("SHALLOW_ADDED")
    deep.items.append("DEEP_ADDED")

    print(f"Original items: {original.items}")  # affected by shallow!
    print(f"Shallow items:  {shallow.items}")
    print(f"Deep items:     {deep.items}")
