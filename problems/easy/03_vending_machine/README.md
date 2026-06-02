# LLD Problem: Vending Machine

**Difficulty:** Easy  
**Patterns used:** State (primary), Singleton, Factory

---

## Problem Statement

Design a vending machine that:
1. Holds multiple products (name, price, quantity)
2. Accepts coins (25c, 50c, $1, $2)
3. Tracks credit inserted
4. Dispenses selected product if sufficient credit
5. Returns change
6. Handles out-of-stock and maintenance states

---

## State Diagram

```
       [insert coin]
       ┌──────────────────────────────────────────┐
       │                                          ▼
  ┌────┴──────┐  [select product]   ┌─────────────────────┐
  │  IDLE     │──────────────────►  │  PRODUCT_SELECTED   │
  └───────────┘                     └──────────┬──────────┘
       ▲                                       │[dispense]
       │[refill/maintenance]                   ▼
  ┌────┴──────┐                     ┌─────────────────────┐
  │  OUT_OF   │◄────────────────────│  DISPENSING         │
  │  STOCK    │  [all products      └─────────────────────┘
  └───────────┘   depleted]
```

---

## Class Diagram

```
VendingMachine (Singleton)
│ - state: VMState
│ - products: dict[str, Product]
│ - credit: float
│ + insert_coin(coin)
│ + select_product(id)
│ + cancel()
│ + refill_product(id, qty)

VMState (abstract)
│ + insert_coin(vm, coin)
│ + select_product(vm, id)
│ + cancel(vm)
│
├── IdleState
├── HasCreditState
├── ProductSelectedState
├── DispensingState
└── OutOfStockState

Product
│ - product_id, name, price, quantity

Coin (Enum)
  QUARTER(0.25), HALF(0.50), ONE(1.00), TWO(2.00)
```

---

## Solution

See `solution.py`
