# Module 3: Design Principles — DRY, KISS, YAGNI

These are the three complementary principles that guide day-to-day coding decisions.

---

## DRY — Don't Repeat Yourself

> "Every piece of knowledge must have a single, unambiguous, authoritative representation within a system."
> — Andy Hunt & Dave Thomas, *The Pragmatic Programmer*

```
BAD: Same logic in multiple places
┌───────────────┐   ┌───────────────┐   ┌───────────────┐
│ UserController│   │ AdminController│  │ APIController │
├───────────────┤   ├───────────────┤   ├───────────────┤
│ validate_email│   │ validate_email│   │ validate_email│
│  (copy-pasted)│   │  (copy-pasted)│   │  (copy-pasted)│
└───────────────┘   └───────────────┘   └───────────────┘
         ↓
   Bug fix needed? Must find and fix all 3 copies.
   New rule added? Must remember to update all 3.

GOOD: Single source of truth
┌───────────────┐   ┌───────────────┐   ┌───────────────┐
│ UserController│   │ AdminController│  │ APIController │
└───────┬───────┘   └───────┬───────┘   └───────┬───────┘
        │                   │                   │
        └───────────────────┼───────────────────┘
                            ▼
                   ┌─────────────────┐
                   │  EmailValidator  │
                   │  validate_email()│
                   └─────────────────┘
```

**DRY ≠ remove all duplication.** Some duplication is accidental (two similar pieces of code that mean different things). DRY is about *knowledge* duplication, not *text* duplication.

---

## KISS — Keep It Simple, Stupid

> "Everything should be made as simple as possible, but not simpler."

```
BAD: Over-engineered for a simple task
                ┌──────────────────────────────┐
                │   AbstractFactoryBuilderProxy │
                │   FizzBuzzStrategyProvider    │
                │   WithCompositeVisitorPattern │
                └──────────────────────────────┘

GOOD: Simple and direct
                ┌──────────────────────────────┐
                │   def fizzbuzz(n):            │
                │       ...                    │
                └──────────────────────────────┘
```

**Signs you're violating KISS:**
- A new team member can't understand the code in 5 minutes
- You need a diagram to explain a function
- The solution has more layers than the problem has dimensions
- You're "future-proofing" for scenarios that don't exist yet

---

## YAGNI — You Ain't Gonna Need It

> "Always implement things when you actually need them, never when you just foresee that you need them."
> — Ron Jeffries, XP co-inventor

```
BAD: Building for imagined future
┌─────────────────────────────────────────────────┐
│  "I'll add plugin support now, even though      │
│   we only have 2 users and the product          │
│   hasn't launched yet."                         │
└─────────────────────────────────────────────────┘
Result: 3 weeks of complex code, 80% of which is
        never used, and you've built the wrong thing.

GOOD: Build what's needed now
┌─────────────────────────────────────────────────┐
│  Build the simplest thing that works.           │
│  Refactor when the need actually appears.       │
│  Code speaks. Speculation doesn't.              │
└─────────────────────────────────────────────────┘
```

---

## How They Work Together

```
DRY  → reduces maintenance burden (no duplicate changes)
KISS → reduces cognitive burden  (simpler to understand)
YAGNI → reduces wasted effort    (don't build what you don't need)

The tension:
  DRY can create wrong abstractions if applied too early (YAGNI says wait)
  KISS says keep it simple, but DRY might add abstraction layers

Rule of three: copy it once (might be coincidence), copy it twice (pattern 
emerging), copy it three times → abstract it. This balances DRY vs YAGNI.
```

---

## Files in This Module

| File | Topic |
|------|-------|
| `code.py` | All three principles with before/after examples |
