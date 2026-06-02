# LLD Problem: Library Management System

**Difficulty:** Easy  
**Patterns used:** Observer, State, Repository, Singleton

---

## Problem Statement

Design a library management system that supports:
1. Managing books (add, remove, search by title/author/ISBN)
2. Member registration
3. Checking out and returning books
4. Tracking overdue books and fines
5. Reserving books that are currently checked out

---

## Clarifying Questions

1. How many copies of a book can exist?
2. How long is the checkout period?
3. What's the fine per day for overdue books?
4. Can a member reserve multiple books?
5. What's the maximum books a member can have at once?

---

## Assumptions

- Multiple copies of same book possible
- Default checkout period: 14 days
- Fine: $0.50/day overdue
- Member limit: 5 books simultaneously
- Reservations are FIFO (queue)

---

## Class Diagram

```
┌──────────────┐         ┌──────────────────┐
│   Library    │ 1    *  │   BookCatalog    │
│  (Singleton) │────────►│                  │
└──────┬───────┘         │ + add_book()     │
       │                 │ + search()       │
       │ manages         └──────────────────┘
       │
   ┌───┴────────┐
   │            │
┌──┴──┐   ┌────┴─────┐
│Book │   │  Member  │
├─────┤   ├──────────┤
│isbn │   │member_id │
│title│   │name      │
│copies│  │checked_out│
└──┬──┘   │fines     │
   │      └──────────┘
   │
   │ has many
┌──┴────────────┐
│  BookCopy     │
├───────────────┤
│copy_id        │
│state: AVAILABLE│
│       CHECKED_OUT│
│       RESERVED │
└───────────────┘

BookLoan — links Member ↔ BookCopy
│ - loan_id
│ - member
│ - book_copy
│ - checkout_date
│ - due_date
│ - return_date
```

---

## Solution

See `solution.py`
