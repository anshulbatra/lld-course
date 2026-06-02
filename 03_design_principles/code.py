"""
DRY, KISS, YAGNI — the three everyday design principles.
"""

import re
from dataclasses import dataclass
from typing import Any


# ════════════════════════════════════════════════════════════════════
# DRY — Don't Repeat Yourself
# ════════════════════════════════════════════════════════════════════

# ─── VIOLATION ────────────────────────────────────────────────────

class BadUserAPI:
    def create_user(self, name: str, email: str, age: int):
        # validation duplicated
        if not name or len(name) < 2:
            raise ValueError("Name too short")
        if "@" not in email:
            raise ValueError("Invalid email")
        if age < 0 or age > 150:
            raise ValueError("Invalid age")
        print(f"Creating user: {name}")

    def update_user(self, user_id: int, name: str, email: str, age: int):
        # validation duplicated — must keep in sync with create_user!
        if not name or len(name) < 2:
            raise ValueError("Name too short")
        if "@" not in email:
            raise ValueError("Invalid email")
        if age < 0 or age > 150:
            raise ValueError("Invalid age")
        print(f"Updating user {user_id}: {name}")


# ─── CORRECT ──────────────────────────────────────────────────────

@dataclass
class UserInput:
    name: str
    email: str
    age: int

    def validate(self) -> None:
        """Single place for all user validation rules."""
        if not self.name or len(self.name) < 2:
            raise ValueError("Name must be at least 2 characters")
        if not re.match(r"[^@]+@[^@]+\.[^@]+", self.email):
            raise ValueError(f"Invalid email: {self.email}")
        if not (0 <= self.age <= 150):
            raise ValueError(f"Invalid age: {self.age}")


class UserAPI:
    def create_user(self, data: UserInput) -> dict:
        data.validate()  # one call — no duplication
        print(f"Creating user: {data.name}")
        return {"id": 1, **data.__dict__}

    def update_user(self, user_id: int, data: UserInput) -> dict:
        data.validate()  # one call — no duplication
        print(f"Updating user {user_id}: {data.name}")
        return {"id": user_id, **data.__dict__}


# ─── DRY in SQL query building ────────────────────────────────────

class BadQueryBuilder:
    def get_active_users(self):
        # "WHERE status = 'active'" repeated everywhere
        return "SELECT * FROM users WHERE status = 'active' ORDER BY name"

    def get_active_admins(self):
        return "SELECT * FROM users WHERE status = 'active' AND role = 'admin'"

    def count_active_users(self):
        return "SELECT COUNT(*) FROM users WHERE status = 'active'"


class QueryBuilder:
    _BASE = "SELECT {cols} FROM users"
    _ACTIVE = "status = 'active'"

    def _where(self, *conditions: str) -> str:
        return f"WHERE {' AND '.join(conditions)}" if conditions else ""

    def get_active_users(self) -> str:
        return f"{self._BASE.format(cols='*')} {self._where(self._ACTIVE)} ORDER BY name"

    def get_active_admins(self) -> str:
        admin_cond = "role = 'admin'"
        return f"{self._BASE.format(cols='*')} {self._where(self._ACTIVE, admin_cond)}"

    def count_active_users(self) -> str:
        return f"{self._BASE.format(cols='COUNT(*)')} {self._where(self._ACTIVE)}"


# ════════════════════════════════════════════════════════════════════
# KISS — Keep It Simple, Stupid
# ════════════════════════════════════════════════════════════════════

# ─── VIOLATION: Over-engineered FizzBuzz ──────────────────────────

class BadFizzBuzzRule:
    def __init__(self, divisor: int, word: str):
        self.divisor = divisor
        self.word = word

    def applies(self, n: int) -> bool:
        return n % self.divisor == 0


class BadFizzBuzzEngine:
    def __init__(self):
        self._rules: list[BadFizzBuzzRule] = []

    def add_rule(self, rule: BadFizzBuzzRule) -> "BadFizzBuzzEngine":
        self._rules.append(rule)
        return self

    def evaluate(self, n: int) -> str:
        result = "".join(r.word for r in self._rules if r.applies(n))
        return result if result else str(n)

    def run(self, limit: int) -> list[str]:
        return [self.evaluate(i) for i in range(1, limit + 1)]


# ─── CORRECT: Direct and clear ────────────────────────────────────

def fizzbuzz(limit: int) -> list[str]:
    result = []
    for i in range(1, limit + 1):
        if i % 15 == 0:
            result.append("FizzBuzz")
        elif i % 3 == 0:
            result.append("Fizz")
        elif i % 5 == 0:
            result.append("Buzz")
        else:
            result.append(str(i))
    return result


# ─── KISS in class design ─────────────────────────────────────────

# BAD: Unnecessary abstraction layers (pointless hierarchy with no behaviour)
class BadAbstractConfigReader:
    def read(self):
        raise NotImplementedError

class BadConfigReaderFactory:
    @staticmethod
    def create(type_: str):
        if type_ == "env": return {}

class BadConfigService:
    def __init__(self, factory):
        self._reader = factory.create("env")


# GOOD: Simple config reader
import os

class Config:
    """Reads from environment with defaults. Dead simple."""

    def __init__(self, defaults: dict[str, Any] | None = None):
        self._defaults = defaults or {}

    def get(self, key: str, default: Any = None) -> Any:
        return os.environ.get(key, self._defaults.get(key, default))

    def require(self, key: str) -> str:
        value = self.get(key)
        if value is None:
            raise EnvironmentError(f"Required config key not set: {key}")
        return value


# ════════════════════════════════════════════════════════════════════
# YAGNI — You Ain't Gonna Need It
# ════════════════════════════════════════════════════════════════════

# ─── VIOLATION: Building imagined future requirements ─────────────

class BadPluginManager:
    """Built for a plugin system nobody asked for."""
    def __init__(self):
        self._plugins: list = []
        self._plugin_hooks: dict = {}
        self._plugin_registry: dict = {}

    def register_plugin(self, name, plugin): ...
    def trigger_hook(self, hook_name, *args): ...
    def list_plugins(self): ...


class BadEmailSender:
    """3 email providers, for a toy app with 10 users."""
    def __init__(self, provider: str):
        if provider == "sendgrid": ...
        elif provider == "ses": ...
        elif provider == "mailgun": ...

    def send_with_retry(self, to, subject, body, retries=3): ...
    def send_bulk(self, recipients, subject, body): ...
    def schedule_send(self, to, subject, body, send_at): ...


# ─── CORRECT: Build what's needed now, refactor when needed ───────

class SimpleEmailSender:
    """For now: log to console. Add real provider when we need it."""

    def send(self, to: str, subject: str, body: str) -> None:
        print(f"[Email] To: {to} | Subject: {subject}")
        # One provider, simple, works. Add more when required.


# ─── The Rule of Three ────────────────────────────────────────────
# Copy it once — might be a coincidence.
# Copy it twice — probably a pattern.
# Copy it THREE times → it's time to abstract.

# First occurrence — just write it
def process_user_payment(user_id: int, amount: float) -> str:
    print(f"Processing ${amount:.2f} for user {user_id}")
    return f"txn_user_{user_id}"

# Second occurrence — still OK, note the similarity
def process_vendor_payment(vendor_id: int, amount: float) -> str:
    print(f"Processing ${amount:.2f} for vendor {vendor_id}")
    return f"txn_vendor_{vendor_id}"

# Third occurrence → now abstract it (YAGNI says wait until you actually need it)
def process_payment(entity_type: str, entity_id: int, amount: float) -> str:
    print(f"Processing ${amount:.2f} for {entity_type} {entity_id}")
    return f"txn_{entity_type}_{entity_id}"


# ─── Demo ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== DRY: User API ===")
    api = UserAPI()
    user = api.create_user(UserInput("Alice", "alice@example.com", 30))
    print(user)
    try:
        api.create_user(UserInput("B", "not-email", -1))
    except ValueError as e:
        print(f"Validation: {e}")

    print("\n=== DRY: Query Builder ===")
    qb = QueryBuilder()
    print(qb.get_active_users())
    print(qb.get_active_admins())
    print(qb.count_active_users())

    print("\n=== KISS: FizzBuzz ===")
    print(fizzbuzz(20))

    print("\n=== KISS: Config ===")
    config = Config(defaults={"DEBUG": "false", "PORT": "8080"})
    print(f"PORT: {config.get('PORT')}")
    print(f"DEBUG: {config.get('DEBUG')}")

    print("\n=== YAGNI: Simple Email ===")
    emailer = SimpleEmailSender()
    emailer.send("alice@example.com", "Hello", "Welcome!")
