"""
Template Method Pattern
Define the skeleton of an algorithm in a base class,
deferring specific steps to subclasses.
The base class controls the flow; subclasses fill in the details.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


# ─── Data Mining / ETL Pipeline ───────────────────────────────────────────────

class DataMiner(ABC):
    """Template Method defines the ETL sequence."""

    def mine(self, source: str) -> list[dict]:
        """Template method — controls the algorithm flow."""
        print(f"\n[{self.__class__.__name__}] Mining from: {source}")
        raw = self.extract(source)
        parsed = self.parse(raw)
        filtered = self.filter_data(parsed)   # hook — has default
        analyzed = self.analyze(filtered)
        self.send_report(analyzed)            # hook — has default
        return analyzed

    @abstractmethod
    def extract(self, source: str) -> str:
        """Step 1: Get raw data from source."""
        ...

    @abstractmethod
    def parse(self, raw: str) -> list[dict]:
        """Step 2: Convert raw data to structured format."""
        ...

    def filter_data(self, data: list[dict]) -> list[dict]:
        """Hook method — subclasses MAY override but don't have to."""
        return data

    @abstractmethod
    def analyze(self, data: list[dict]) -> list[dict]:
        """Step 3: Process and enrich data."""
        ...

    def send_report(self, data: list[dict]) -> None:
        """Hook method — default implementation."""
        print(f"  Report: {len(data)} records processed")


class CSVMiner(DataMiner):
    def extract(self, source: str) -> str:
        print(f"  Reading CSV file: {source}")
        return "name,age,city\nAlice,30,NYC\nBob,25,LA\nCharlie,35,NYC"

    def parse(self, raw: str) -> list[dict]:
        lines = raw.strip().split("\n")
        headers = lines[0].split(",")
        return [dict(zip(headers, row.split(","))) for row in lines[1:]]

    def filter_data(self, data: list[dict]) -> list[dict]:
        # Only NYC residents
        return [r for r in data if r.get("city") == "NYC"]

    def analyze(self, data: list[dict]) -> list[dict]:
        for record in data:
            record["age"] = int(record["age"])
            record["is_senior"] = record["age"] >= 35
        return data


class JSONMiner(DataMiner):
    def extract(self, source: str) -> str:
        print(f"  Fetching JSON from: {source}")
        return '[{"id": 1, "score": 85}, {"id": 2, "score": 42}, {"id": 3, "score": 91}]'

    def parse(self, raw: str) -> list[dict]:
        import json
        return json.loads(raw)

    def filter_data(self, data: list[dict]) -> list[dict]:
        # Only passing scores
        return [r for r in data if r["score"] >= 50]

    def analyze(self, data: list[dict]) -> list[dict]:
        avg = sum(r["score"] for r in data) / len(data) if data else 0
        for record in data:
            record["above_average"] = record["score"] > avg
        return data

    def send_report(self, data: list[dict]) -> None:
        avg = sum(r["score"] for r in data) / len(data) if data else 0
        print(f"  JSON Report: {len(data)} passing, avg score={avg:.1f}")


# ─── Game Turn Template ───────────────────────────────────────────────────────

class GameTurn(ABC):
    def play_turn(self, player_name: str) -> None:
        """Template Method: turn sequence."""
        print(f"\n--- {player_name}'s Turn ---")
        self.take_action()
        if self.has_bonus_action():
            print("  Bonus action available!")
            self.take_bonus_action()
        self.end_turn()

    @abstractmethod
    def take_action(self) -> None: ...

    def has_bonus_action(self) -> bool:
        """Hook — default: no bonus action."""
        return False

    def take_bonus_action(self) -> None:
        """Hook — called only if has_bonus_action() is True."""
        pass

    def end_turn(self) -> None:
        """Final step — can be overridden."""
        print("  Turn ended.")


class WarriorTurn(GameTurn):
    def take_action(self) -> None:
        print("  Warrior attacks with sword!")

    def has_bonus_action(self) -> bool:
        return True

    def take_bonus_action(self) -> None:
        print("  Warrior uses shield bash!")


class MageTurn(GameTurn):
    def take_action(self) -> None:
        print("  Mage casts Fireball!")

    def end_turn(self) -> None:
        print("  Mage replenishes mana.")
        super().end_turn()


class ArcherTurn(GameTurn):
    def take_action(self) -> None:
        print("  Archer shoots two arrows!")


# ─── Report Generator Template ────────────────────────────────────────────────

class ReportGenerator(ABC):
    def generate(self, title: str, data: list[dict]) -> str:
        """Template method."""
        parts = []
        parts.append(self.header(title))
        parts.append(self.body(data))
        parts.append(self.footer())
        return "\n".join(parts)

    @abstractmethod
    def header(self, title: str) -> str: ...

    @abstractmethod
    def body(self, data: list[dict]) -> str: ...

    def footer(self) -> str:
        return "--- End of Report ---"


class HTMLReport(ReportGenerator):
    def header(self, title: str) -> str:
        return f"<html><head><title>{title}</title></head><body><h1>{title}</h1>"

    def body(self, data: list[dict]) -> str:
        rows = "".join(
            "<tr>" + "".join(f"<td>{v}</td>" for v in row.values()) + "</tr>"
            for row in data
        )
        return f"<table>{rows}</table>"

    def footer(self) -> str:
        return "</body></html>"


class MarkdownReport(ReportGenerator):
    def header(self, title: str) -> str:
        return f"# {title}\n"

    def body(self, data: list[dict]) -> str:
        if not data:
            return "*No data*"
        headers = list(data[0].keys())
        sep = "| " + " | ".join("---" for _ in headers) + " |"
        header_row = "| " + " | ".join(headers) + " |"
        rows = [
            "| " + " | ".join(str(row.get(h, "")) for h in headers) + " |"
            for row in data
        ]
        return "\n".join([header_row, sep, *rows])


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Template Method: Data Mining ===")
    csv_miner = CSVMiner()
    result = csv_miner.mine("users.csv")
    print(f"Result: {result}")

    json_miner = JSONMiner()
    result = json_miner.mine("https://api.example.com/scores")
    print(f"Result: {result}")

    print("\n=== Template Method: Game Turns ===")
    warrior = WarriorTurn()
    mage = MageTurn()
    archer = ArcherTurn()

    warrior.play_turn("Aragorn")
    mage.play_turn("Gandalf")
    archer.play_turn("Legolas")

    print("\n=== Template Method: Report Generation ===")
    data = [
        {"name": "Alice", "score": 95, "grade": "A"},
        {"name": "Bob", "score": 82, "grade": "B"},
    ]
    md_report = MarkdownReport()
    print(md_report.generate("Student Results", data))
