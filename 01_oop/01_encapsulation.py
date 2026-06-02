"""
Encapsulation — bundling data with the methods that operate on it,
and restricting direct access to internals.

Key Python conventions:
  _name   → protected (convention: "don't touch externally")
  __name  → private (name-mangled: truly hard to access from outside)
"""

from datetime import datetime


# ─── BAD: No encapsulation ───────────────────────────────────────────────────

class BadBankAccount:
    def __init__(self, owner: str, balance: float):
        self.owner = owner
        self.balance = balance  # public — anyone can set it to -99999


# External code can do:
# account = BadBankAccount("Alice", 1000)
# account.balance = -99999  # invalid state, no protection!


# ─── GOOD: Encapsulated ──────────────────────────────────────────────────────

class BankAccount:
    def __init__(self, owner: str, initial_balance: float = 0.0):
        self._owner = owner                  # protected
        self.__balance = initial_balance     # private (name-mangled)
        self.__transactions: list[str] = []

    # Read-only property — balance can be read but not set directly
    @property
    def balance(self) -> float:
        return self.__balance

    @property
    def owner(self) -> str:
        return self._owner

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError(f"Deposit amount must be positive, got {amount}")
        self.__balance += amount
        self.__record(f"DEPOSIT  +{amount:.2f}")

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError(f"Withdrawal amount must be positive, got {amount}")
        if amount > self.__balance:
            raise ValueError(f"Insufficient funds: balance={self.__balance:.2f}, requested={amount:.2f}")
        self.__balance -= amount
        self.__record(f"WITHDRAW -{amount:.2f}")

    def get_statement(self) -> str:
        lines = [f"Account: {self._owner}", f"Balance: {self.__balance:.2f}", "---"]
        lines.extend(self.__transactions)
        return "\n".join(lines)

    def __record(self, entry: str) -> None:
        """Private — only BankAccount itself should call this."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.__transactions.append(f"{timestamp}  {entry}")

    def __repr__(self) -> str:
        return f"BankAccount(owner={self._owner!r}, balance={self.__balance:.2f})"


# ─── Demonstrating name mangling ─────────────────────────────────────────────

class Child(BankAccount):
    def hack_attempt(self):
        # self.__balance won't work — Python mangles it to _BankAccount__balance
        # This prevents accidental overriding in subclasses
        try:
            return self.__balance  # AttributeError: '_Child__balance'
        except AttributeError:
            return "Cannot access __balance from Child class"


# ─── Real-world example: Temperature sensor with validation ──────────────────

class TemperatureSensor:
    ABSOLUTE_ZERO_C = -273.15

    def __init__(self, location: str):
        self._location = location
        self.__celsius: float = 20.0  # default room temperature

    @property
    def celsius(self) -> float:
        return self.__celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        if value < self.ABSOLUTE_ZERO_C:
            raise ValueError(f"Temperature cannot be below absolute zero ({self.ABSOLUTE_ZERO_C}°C)")
        self.__celsius = value

    @property
    def fahrenheit(self) -> float:
        return self.__celsius * 9 / 5 + 32

    @fahrenheit.setter
    def fahrenheit(self, value: float) -> None:
        self.celsius = (value - 32) * 5 / 9  # reuse celsius setter validation

    @property
    def kelvin(self) -> float:
        return self.__celsius - self.ABSOLUTE_ZERO_C

    def __repr__(self) -> str:
        return f"TemperatureSensor(location={self._location!r}, temp={self.__celsius}°C)"


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== BankAccount ===")
    account = BankAccount("Alice", 1000.0)
    account.deposit(500)
    account.withdraw(200)
    print(account.get_statement())
    print()

    # Trying to directly access private attribute
    try:
        print(account.__balance)  # AttributeError
    except AttributeError as e:
        print(f"Direct access blocked: {e}")

    # But name-mangled access IS possible (just not recommended)
    print(f"Via name mangling: {account._BankAccount__balance}")
    print()

    print("=== TemperatureSensor ===")
    sensor = TemperatureSensor("Living Room")
    sensor.celsius = 25.0
    print(f"C={sensor.celsius}, F={sensor.fahrenheit:.1f}, K={sensor.kelvin:.2f}")
    sensor.fahrenheit = 32.0
    print(f"Set to 32°F → C={sensor.celsius:.2f}")

    try:
        sensor.celsius = -500  # below absolute zero
    except ValueError as e:
        print(f"Validation caught: {e}")
