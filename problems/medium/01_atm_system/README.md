# LLD Problem: ATM System

**Difficulty:** Medium  
**Patterns used:** State, Chain of Responsibility, Template Method, Singleton

---

## Problem Statement

Design an ATM system that supports:
1. Card authentication (PIN validation)
2. Balance inquiry
3. Cash withdrawal
4. Fund deposit
5. Money transfer between accounts
6. Transaction history
7. Handle insufficient funds, wrong PIN (3 attempts → block card)

---

## State Diagram

```
         [insert card]              [PIN correct]
  ┌──────────────────┐    ┌────────────────────────────┐
  │      IDLE        │───►│     CARD_INSERTED          │───►┌───────────────┐
  └──────────────────┘    └────────────────────────────┘    │  AUTHENTICATED│
          ▲               [PIN wrong × 3]→ BLOCKED          └───────┬───────┘
          │                                                          │ [select]
          │ [logout/timeout]                              ┌──────────▼───────────┐
          │                                               │   TRANSACTION        │
          └───────────────────────────────────────────────┤   (select menu)      │
                                                          └──────────────────────┘
```

---

## Class Diagram

```
ATM (Singleton)
│ - state: ATMState
│ - current_account: Account
│ - cash_dispenser: CashDispenser
│ + insert_card(card)
│ + enter_pin(pin)
│ + select_transaction(type)
│ + withdraw(amount)
│ + deposit(amount)
│ + check_balance()
│ + eject_card()

ATMState (abstract)
├── IdleState
├── CardInsertedState
├── AuthenticatedState
└── BlockedState

Bank (holds accounts)
Account
├── SavingsAccount
└── CheckingAccount

Card
CashDispenser
TransactionLog
```

---

## Solution

See `solution.py`
