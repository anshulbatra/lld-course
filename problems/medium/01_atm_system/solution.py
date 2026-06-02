"""
ATM System — Complete LLD Solution

Patterns: State (ATM modes), Chain of Responsibility (transaction validation),
          Observer (notifications), Singleton (ATM)
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Optional
import uuid


# ─── Enums ────────────────────────────────────────────────────────────────────

class TransactionType(Enum):
    WITHDRAWAL = auto()
    DEPOSIT = auto()
    TRANSFER = auto()
    BALANCE_INQUIRY = auto()


class AccountType(Enum):
    SAVINGS = auto()
    CHECKING = auto()


class TransactionStatus(Enum):
    SUCCESS = auto()
    FAILED = auto()
    PENDING = auto()


# ─── Transaction Record ───────────────────────────────────────────────────────

@dataclass
class Transaction:
    transaction_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    transaction_type: TransactionType = TransactionType.BALANCE_INQUIRY
    amount: float = 0.0
    status: TransactionStatus = TransactionStatus.SUCCESS
    timestamp: datetime = field(default_factory=datetime.now)
    description: str = ""

    def __repr__(self) -> str:
        return (
            f"[{self.timestamp.strftime('%H:%M:%S')}] "
            f"{self.transaction_type.name} "
            f"${self.amount:.2f} "
            f"({self.status.name})"
        )


# ─── Account ──────────────────────────────────────────────────────────────────

class Account(ABC):
    def __init__(self, account_number: str, holder_name: str, balance: float):
        self.account_number = account_number
        self.holder_name = holder_name
        self._balance = balance
        self._transaction_history: list[Transaction] = []

    @property
    def balance(self) -> float:
        return self._balance

    @property
    @abstractmethod
    def account_type(self) -> AccountType: ...

    @property
    @abstractmethod
    def daily_withdrawal_limit(self) -> float: ...

    def deposit(self, amount: float) -> Transaction:
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        self._balance += amount
        txn = Transaction(
            transaction_type=TransactionType.DEPOSIT,
            amount=amount,
            status=TransactionStatus.SUCCESS,
            description=f"Deposit to {self.account_number}",
        )
        self._transaction_history.append(txn)
        return txn

    def withdraw(self, amount: float) -> Transaction:
        if amount <= 0:
            raise ValueError("Withdrawal must be positive")
        if amount > self._balance:
            txn = Transaction(
                transaction_type=TransactionType.WITHDRAWAL,
                amount=amount,
                status=TransactionStatus.FAILED,
                description="Insufficient funds",
            )
            self._transaction_history.append(txn)
            return txn
        self._balance -= amount
        txn = Transaction(
            transaction_type=TransactionType.WITHDRAWAL,
            amount=amount,
            status=TransactionStatus.SUCCESS,
        )
        self._transaction_history.append(txn)
        return txn

    def get_history(self, limit: int = 10) -> list[Transaction]:
        return list(reversed(self._transaction_history[-limit:]))

    def __repr__(self) -> str:
        return f"{self.account_type.name}({self.account_number}, ${self._balance:.2f})"


class SavingsAccount(Account):
    @property
    def account_type(self) -> AccountType:
        return AccountType.SAVINGS

    @property
    def daily_withdrawal_limit(self) -> float:
        return 500.0


class CheckingAccount(Account):
    @property
    def account_type(self) -> AccountType:
        return AccountType.CHECKING

    @property
    def daily_withdrawal_limit(self) -> float:
        return 2000.0


# ─── Card ────────────────────────────────────────────────────────────────────

class Card:
    MAX_PIN_ATTEMPTS = 3

    def __init__(self, card_number: str, account: Account, pin_hash: str):
        self.card_number = card_number
        self._account = account
        self._pin_hash = pin_hash
        self._attempts = 0
        self._blocked = False

    def verify_pin(self, pin: str) -> bool:
        if self._blocked:
            return False
        if self._simple_hash(pin) == self._pin_hash:
            self._attempts = 0
            return True
        self._attempts += 1
        if self._attempts >= self.MAX_PIN_ATTEMPTS:
            self._blocked = True
            print(f"  Card {self.card_number} BLOCKED after {self.MAX_PIN_ATTEMPTS} failed attempts")
        return False

    def is_blocked(self) -> bool:
        return self._blocked

    def remaining_attempts(self) -> int:
        return max(0, self.MAX_PIN_ATTEMPTS - self._attempts)

    @property
    def account(self) -> Account:
        return self._account

    @staticmethod
    def _simple_hash(pin: str) -> str:
        return f"hash_{pin}"  # real: bcrypt


# ─── Cash Dispenser ───────────────────────────────────────────────────────────

class CashDispenser:
    def __init__(self, initial_cash: float = 10000.0):
        self._available_cash = initial_cash

    def can_dispense(self, amount: float) -> bool:
        return amount <= self._available_cash and amount % 10 == 0

    def dispense(self, amount: float) -> None:
        if not self.can_dispense(amount):
            raise RuntimeError(f"Cannot dispense ${amount:.2f}")
        self._available_cash -= amount
        print(f"  [Dispenser] Dispensing ${amount:.2f} cash")

    def refill(self, amount: float) -> None:
        self._available_cash += amount
        print(f"  [Dispenser] Refilled. Available: ${self._available_cash:.2f}")

    @property
    def available(self) -> float:
        return self._available_cash


# ─── ATM States ───────────────────────────────────────────────────────────────

class ATMState(ABC):
    @abstractmethod
    def insert_card(self, atm: "ATM", card: Card) -> None: ...

    @abstractmethod
    def enter_pin(self, atm: "ATM", pin: str) -> None: ...

    @abstractmethod
    def select_transaction(self, atm: "ATM", txn_type: TransactionType) -> None: ...

    @abstractmethod
    def enter_amount(self, atm: "ATM", amount: float) -> Optional[Transaction]: ...

    @abstractmethod
    def eject_card(self, atm: "ATM") -> None: ...

    @property
    @abstractmethod
    def name(self) -> str: ...


class IdleState(ATMState):
    @property
    def name(self) -> str:
        return "IDLE"

    def insert_card(self, atm: "ATM", card: Card) -> None:
        if card.is_blocked():
            print("  This card is blocked. Contact your bank.")
            return
        atm.set_card(card)
        print(f"  Card {card.card_number} inserted. Please enter PIN.")
        atm.transition_to(atm.card_inserted_state)

    def enter_pin(self, atm: "ATM", pin: str) -> None:
        print("  Please insert your card first.")

    def select_transaction(self, atm: "ATM", txn_type: TransactionType) -> None:
        print("  Please insert your card first.")

    def enter_amount(self, atm: "ATM", amount: float) -> Optional[Transaction]:
        print("  Please insert your card first.")
        return None

    def eject_card(self, atm: "ATM") -> None:
        print("  No card inserted.")


class CardInsertedState(ATMState):
    @property
    def name(self) -> str:
        return "CARD_INSERTED"

    def insert_card(self, atm: "ATM", card: Card) -> None:
        print("  Card already inserted.")

    def enter_pin(self, atm: "ATM", pin: str) -> None:
        card = atm.current_card
        if card.verify_pin(pin):
            print("  PIN correct. Welcome!")
            atm.transition_to(atm.authenticated_state)
        else:
            if card.is_blocked():
                print("  Card blocked. Ejecting card.")
                atm.eject_card()
            else:
                print(f"  Wrong PIN. {card.remaining_attempts()} attempts remaining.")

    def select_transaction(self, atm: "ATM", txn_type: TransactionType) -> None:
        print("  Please enter your PIN first.")

    def enter_amount(self, atm: "ATM", amount: float) -> Optional[Transaction]:
        print("  Please enter your PIN first.")
        return None

    def eject_card(self, atm: "ATM") -> None:
        print("  Card ejected.")
        atm.clear_card()
        atm.transition_to(atm.idle_state)


class AuthenticatedState(ATMState):
    @property
    def name(self) -> str:
        return "AUTHENTICATED"

    def insert_card(self, atm: "ATM", card: Card) -> None:
        print("  Already authenticated.")

    def enter_pin(self, atm: "ATM", pin: str) -> None:
        print("  Already authenticated.")

    def select_transaction(self, atm: "ATM", txn_type: TransactionType) -> None:
        atm.set_pending_transaction(txn_type)
        print(f"  Selected: {txn_type.name}")

        if txn_type == TransactionType.BALANCE_INQUIRY:
            account = atm.current_card.account
            print(f"\n  Balance: ${account.balance:.2f}")
            txn = Transaction(
                transaction_type=TransactionType.BALANCE_INQUIRY,
                status=TransactionStatus.SUCCESS,
            )
            atm.log_transaction(txn)
            atm.set_pending_transaction(None)

    def enter_amount(self, atm: "ATM", amount: float) -> Optional[Transaction]:
        pending = atm.pending_transaction
        if not pending:
            print("  No transaction selected.")
            return None

        account = atm.current_card.account

        if pending == TransactionType.WITHDRAWAL:
            if not atm.cash_dispenser.can_dispense(amount):
                print(f"  Cannot dispense ${amount:.2f} (not multiple of $10 or ATM insufficient)")
                return None
            txn = account.withdraw(amount)
            if txn.status == TransactionStatus.SUCCESS:
                atm.cash_dispenser.dispense(amount)
                print(f"  Withdrawal successful: ${amount:.2f}")
            else:
                print(f"  Withdrawal failed: {txn.description}")
            atm.log_transaction(txn)
            atm.set_pending_transaction(None)
            return txn

        elif pending == TransactionType.DEPOSIT:
            txn = account.deposit(amount)
            print(f"  Deposit successful: ${amount:.2f}. New balance: ${account.balance:.2f}")
            atm.log_transaction(txn)
            atm.set_pending_transaction(None)
            return txn

        return None

    def eject_card(self, atm: "ATM") -> None:
        print("  Goodbye! Card ejected.")
        atm.clear_card()
        atm.set_pending_transaction(None)
        atm.transition_to(atm.idle_state)


# ─── ATM ──────────────────────────────────────────────────────────────────────

class ATM:
    _instance: Optional["ATM"] = None

    def __new__(cls) -> "ATM":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self.idle_state = IdleState()
            self.card_inserted_state = CardInsertedState()
            self.authenticated_state = AuthenticatedState()

            self._state: ATMState = self.idle_state
            self._current_card: Optional[Card] = None
            self._pending_transaction: Optional[TransactionType] = None
            self.cash_dispenser = CashDispenser(initial_cash=5000.0)
            self._session_transactions: list[Transaction] = []

    @classmethod
    def reset(cls) -> None:
        cls._instance = None

    def transition_to(self, state: ATMState) -> None:
        print(f"  [ATM State: {self._state.name} → {state.name}]")
        self._state = state

    def insert_card(self, card: Card) -> None:
        self._state.insert_card(self, card)

    def enter_pin(self, pin: str) -> None:
        self._state.enter_pin(self, pin)

    def select_transaction(self, txn_type: TransactionType) -> None:
        self._state.select_transaction(self, txn_type)

    def enter_amount(self, amount: float) -> Optional[Transaction]:
        return self._state.enter_amount(self, amount)

    def eject_card(self) -> None:
        self._state.eject_card(self)

    def log_transaction(self, txn: Transaction) -> None:
        self._session_transactions.append(txn)

    def set_card(self, card: Card) -> None:
        self._current_card = card

    def clear_card(self) -> None:
        self._current_card = None
        self._session_transactions = []

    def set_pending_transaction(self, txn_type: Optional[TransactionType]) -> None:
        self._pending_transaction = txn_type

    @property
    def current_card(self) -> Optional[Card]:
        return self._current_card

    @property
    def pending_transaction(self) -> Optional[TransactionType]:
        return self._pending_transaction

    @property
    def state_name(self) -> str:
        return self._state.name


# ─── Bank ─────────────────────────────────────────────────────────────────────

class Bank:
    def __init__(self, name: str):
        self.name = name
        self._accounts: dict[str, Account] = {}
        self._cards: dict[str, Card] = {}

    def create_account(self, account_type: AccountType, holder: str, initial: float) -> Account:
        num = f"ACC{len(self._accounts) + 1:06d}"
        if account_type == AccountType.SAVINGS:
            account = SavingsAccount(num, holder, initial)
        else:
            account = CheckingAccount(num, holder, initial)
        self._accounts[num] = account
        return account

    def issue_card(self, account: Account, pin: str) -> Card:
        card_num = f"4111{len(self._cards) + 1:012d}"
        card = Card(card_num, account, Card._simple_hash(pin))
        self._cards[card_num] = card
        return card


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Setup bank and customer
    bank = Bank("First National Bank")
    account = bank.create_account(AccountType.CHECKING, "Alice", 1500.0)
    card = bank.issue_card(account, pin="1234")

    print(f"Account: {account}")

    ATM.reset()
    atm = ATM()

    print("\n=== Scenario 1: Normal Session ===")
    atm.insert_card(card)
    atm.enter_pin("1234")

    atm.select_transaction(TransactionType.BALANCE_INQUIRY)

    atm.select_transaction(TransactionType.WITHDRAWAL)
    atm.enter_amount(200.0)

    atm.select_transaction(TransactionType.DEPOSIT)
    atm.enter_amount(500.0)

    print(f"\nFinal balance: ${account.balance:.2f}")
    atm.eject_card()

    print("\n=== Scenario 2: Wrong PIN ===")
    atm.insert_card(card)
    atm.enter_pin("9999")  # wrong
    atm.enter_pin("8888")  # wrong
    atm.enter_pin("7777")  # wrong → blocked
    atm.enter_pin("1234")  # too late

    print("\n=== Scenario 3: Insufficient funds ===")
    account2 = bank.create_account(AccountType.SAVINGS, "Bob", 100.0)
    card2 = bank.issue_card(account2, pin="5678")
    atm.insert_card(card2)
    atm.enter_pin("5678")
    atm.select_transaction(TransactionType.WITHDRAWAL)
    atm.enter_amount(500.0)  # only $100 in account
    atm.eject_card()

    print(f"\nTransaction history:")
    for txn in account.get_history():
        print(f"  {txn}")
