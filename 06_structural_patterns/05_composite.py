"""
Composite Pattern
Treat individual objects (leaves) and groups (composites) the same way
through a common interface. Enables recursive tree structures.
"""

from abc import ABC, abstractmethod
from typing import Iterator


# ─── Component Interface ──────────────────────────────────────────────────────

class FileSystemComponent(ABC):
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def get_size(self) -> int:  # bytes
        ...

    @abstractmethod
    def display(self, indent: int = 0) -> None:
        ...

    @abstractmethod
    def __iter__(self) -> Iterator["FileSystemComponent"]:
        ...

    def is_directory(self) -> bool:
        return False


# ─── Leaf ─────────────────────────────────────────────────────────────────────

class File(FileSystemComponent):
    def __init__(self, name: str, size: int):
        super().__init__(name)
        self._size = size

    def get_size(self) -> int:
        return self._size

    def display(self, indent: int = 0) -> None:
        print(f"{'  ' * indent}📄 {self.name} ({self._size:,} bytes)")

    def __iter__(self) -> Iterator["FileSystemComponent"]:
        return iter([])  # leaf has no children


# ─── Composite ────────────────────────────────────────────────────────────────

class Directory(FileSystemComponent):
    def __init__(self, name: str):
        super().__init__(name)
        self._children: list[FileSystemComponent] = []

    def add(self, component: FileSystemComponent) -> "Directory":
        self._children.append(component)
        return self

    def remove(self, name: str) -> bool:
        original_len = len(self._children)
        self._children = [c for c in self._children if c.name != name]
        return len(self._children) < original_len

    def get_size(self) -> int:
        return sum(child.get_size() for child in self._children)

    def is_directory(self) -> bool:
        return True

    def display(self, indent: int = 0) -> None:
        size_kb = self.get_size() / 1024
        print(f"{'  ' * indent}📁 {self.name}/ ({size_kb:.1f} KB)")
        for child in self._children:
            child.display(indent + 1)

    def __iter__(self) -> Iterator["FileSystemComponent"]:
        return iter(self._children)

    def find(self, name: str) -> list["FileSystemComponent"]:
        """Recursive search — works transparently on leaves and composites."""
        results = []
        for child in self._children:
            if child.name == name:
                results.append(child)
            if child.is_directory():
                results.extend(child.find(name))  # type: ignore
        return results


# ─── Menus: another common Composite use case ────────────────────────────────

class MenuComponent(ABC):
    @abstractmethod
    def render(self, depth: int = 0) -> None: ...

    @abstractmethod
    def get_price(self) -> float: ...


class MenuItem(MenuComponent):
    def __init__(self, name: str, price: float, description: str = ""):
        self.name = name
        self.price = price
        self.description = description

    def render(self, depth: int = 0) -> None:
        indent = "  " * depth
        print(f"{indent}• {self.name} ........ ${self.price:.2f}")
        if self.description:
            print(f"{indent}  ({self.description})")

    def get_price(self) -> float:
        return self.price


class Menu(MenuComponent):
    def __init__(self, name: str):
        self.name = name
        self._items: list[MenuComponent] = []

    def add(self, item: MenuComponent) -> "Menu":
        self._items.append(item)
        return self

    def render(self, depth: int = 0) -> None:
        indent = "  " * depth
        print(f"{indent}[ {self.name.upper()} ]")
        for item in self._items:
            item.render(depth + 1)

    def get_price(self) -> float:
        return sum(item.get_price() for item in self._items)


# ─── Organization Chart ───────────────────────────────────────────────────────

class OrgNode(ABC):
    @abstractmethod
    def get_salary_budget(self) -> float: ...

    @abstractmethod
    def display(self, indent: int = 0) -> None: ...

    @abstractmethod
    def head_count(self) -> int: ...


class Employee(OrgNode):
    def __init__(self, name: str, title: str, salary: float):
        self.name = name
        self.title = title
        self.salary = salary

    def get_salary_budget(self) -> float:
        return self.salary

    def head_count(self) -> int:
        return 1

    def display(self, indent: int = 0) -> None:
        print(f"{'  ' * indent}👤 {self.name} ({self.title}) — ${self.salary:,.0f}")


class Department(OrgNode):
    def __init__(self, name: str, manager: Employee):
        self.name = name
        self.manager = manager
        self._members: list[OrgNode] = []

    def add(self, member: OrgNode) -> "Department":
        self._members.append(member)
        return self

    def get_salary_budget(self) -> float:
        return self.manager.salary + sum(m.get_salary_budget() for m in self._members)

    def head_count(self) -> int:
        return 1 + sum(m.head_count() for m in self._members)

    def display(self, indent: int = 0) -> None:
        print(f"{'  ' * indent}🏢 {self.name} (Manager: {self.manager.name})")
        self.manager.display(indent + 1)
        for member in self._members:
            member.display(indent + 1)


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== File System Composite ===")
    root = Directory("root")
    (root
     .add(File("README.md", 2048))
     .add(
         Directory("src")
         .add(File("main.py", 5120))
         .add(File("utils.py", 3072))
         .add(
             Directory("models")
             .add(File("user.py", 2048))
             .add(File("order.py", 4096))
         )
     )
     .add(
         Directory("tests")
         .add(File("test_main.py", 8192))
         .add(File("test_utils.py", 4096))
     )
     .add(File("requirements.txt", 512))
    )

    root.display()
    print(f"\nTotal size: {root.get_size():,} bytes")
    print(f"\nSearch 'utils.py': {[f.name for f in root.find('utils.py')]}")

    print("\n=== Menu Composite ===")
    breakfast = (
        Menu("Breakfast")
        .add(MenuItem("Pancakes", 9.99, "with maple syrup"))
        .add(MenuItem("Eggs Benedict", 12.99))
        .add(
            Menu("Beverages")
            .add(MenuItem("Coffee", 3.50))
            .add(MenuItem("Orange Juice", 4.00))
        )
    )

    lunch = (
        Menu("Lunch")
        .add(MenuItem("Caesar Salad", 11.99))
        .add(MenuItem("Club Sandwich", 14.99))
    )

    all_day_menu = Menu("All Day Menu").add(breakfast).add(lunch)
    all_day_menu.render()

    print("\n=== Organization Chart ===")
    ceo = Employee("Alice", "CEO", 300000)
    cto = Employee("Bob", "CTO", 200000)
    engineering = (
        Department("Engineering", cto)
        .add(Employee("Carol", "Senior Engineer", 120000))
        .add(Employee("Dave", "Engineer", 100000))
    )
    company = Department("Acme Corp", ceo).add(engineering)
    company.display()
    print(f"\nTotal budget: ${company.get_salary_budget():,.0f}")
    print(f"Head count: {company.head_count()}")
