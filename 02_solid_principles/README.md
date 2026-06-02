# Module 2: SOLID Principles

SOLID is the **single most important topic** in LLD interviews. Every design pattern is a concrete application of one or more SOLID principles. Master these and everything else falls into place.

---

## The 5 Principles at a Glance

```
S — Single Responsibility Principle  →  One class, one job
O — Open/Closed Principle            →  Open to extend, closed to modify
L — Liskov Substitution Principle    →  Subtypes must be substitutable
I — Interface Segregation Principle  →  Thin interfaces over fat ones
D — Dependency Inversion Principle   →  Depend on abstractions, not concretions
```

---

## S — Single Responsibility Principle (SRP)

> "A class should have only one reason to change."

**One class = one responsibility = one actor that could demand a change.**

```
BAD: God class with multiple responsibilities
┌──────────────────────────────────┐
│           UserManager            │
├──────────────────────────────────┤
│ + create_user()                  │  ← DB logic
│ + send_welcome_email()           │  ← Email logic
│ + generate_pdf_report()          │  ← Reporting logic
│ + validate_user_input()          │  ← Validation logic
└──────────────────────────────────┘
4 reasons to change = 4 responsibilities = bad

GOOD: Each class has one reason to change
┌─────────────────┐   ┌──────────────────┐   ┌───────────────────┐
│  UserRepository │   │  EmailService    │   │  UserReportPDF    │
├─────────────────┤   ├──────────────────┤   ├───────────────────┤
│ + create_user() │   │ + send_welcome() │   │ + generate()      │
│ + find_by_id()  │   │ + send_reset()   │   └───────────────────┘
└─────────────────┘   └──────────────────┘
```

**Interview tip:** If you describe a class with "and", it probably violates SRP.
- "This class handles users **AND** sends emails" → split it!

---

## O — Open/Closed Principle (OCP)

> "Software entities should be open for extension but closed for modification."

**Adding new behavior should not require editing existing code.**

```
BAD: Adding a new shape requires modifying AreaCalculator
┌────────────────────────────────────────────┐
│           AreaCalculator                   │
├────────────────────────────────────────────┤
│ + calculate(shape):                        │
│     if shape.type == "circle": ...         │
│     elif shape.type == "rectangle": ...    │
│     elif shape.type == "triangle": ...     │
│     # Must edit to add new shape!          │
└────────────────────────────────────────────┘

GOOD: New shapes extend Shape, AreaCalculator never changes
          <<abstract>>
         ┌───────────┐
         │   Shape   │
         ├───────────┤
         │ + area()  │
         └─────┬─────┘
               │
    ┌──────────┼──────────┐
    │          │          │
┌───┴───┐  ┌──┴──┐  ┌────┴────┐
│Circle │  │Rect │  │Triangle │  ← extend without modifying
└───────┘  └─────┘  └─────────┘
```

---

## L — Liskov Substitution Principle (LSP)

> "Subtypes must be substitutable for their base types without altering program correctness."

**If S is a subtype of T, you should be able to use S wherever T is expected — without anything breaking.**

```
CLASSIC VIOLATION: Rectangle → Square
┌─────────────────────┐
│     Rectangle       │
├─────────────────────┤
│ + set_width(w)      │  w and h are independent
│ + set_height(h)     │
│ + area()            │
└──────────┬──────────┘
           │
    ┌──────┴──────┐
    │   Square    │  ← Square overrides set_width to also set height
    └─────────────┘    BREAKS LSP: code expecting Rectangle will fail

RULE: If you override a method in a way that STRENGTHENS preconditions
      or WEAKENS postconditions, you violate LSP.
```

**LSP rules:**
- **Preconditions** can only be weakened in subtypes (accept more)
- **Postconditions** can only be strengthened in subtypes (guarantee more)
- **Invariants** must be preserved

---

## I — Interface Segregation Principle (ISP)

> "Clients should not be forced to depend on interfaces they don't use."

**Fat interfaces create unnecessary coupling. Prefer many small interfaces.**

```
BAD: Fat interface forces all implementors to implement everything
┌──────────────────────────────────────┐
│          <<interface>>               │
│           IWorker                    │
├──────────────────────────────────────┤
│ + work()                             │
│ + eat()                              │
│ + sleep()                            │  ← Robots don't eat/sleep!
└──────────────────────────────────────┘
         ↓                   ↓
   HumanWorker          RobotWorker
   (implements all)     (forced to stub eat/sleep)

GOOD: Segregated interfaces
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ <<interface>>│  │ <<interface>>│  │ <<interface>>│
│  IWorkable   │  │  IFeedable   │  │  ISleepable  │
├──────────────┤  ├──────────────┤  ├──────────────┤
│ + work()     │  │ + eat()      │  │ + sleep()    │
└──────┬───────┘  └──────┬───────┘  └──────┬───────┘
       │                 │                 │
    Robot          HumanWorker      HumanWorker
  (IWorkable)    (all three)       (all three)
```

---

## D — Dependency Inversion Principle (DIP)

> "High-level modules should not depend on low-level modules. Both should depend on abstractions."

**The most powerful SOLID principle for testability and flexibility.**

```
BAD: High-level OrderService depends on low-level MySQLDatabase
┌─────────────────┐          ┌────────────────────┐
│  OrderService   │ ──────→  │   MySQLDatabase    │
│  (high-level)   │  depends │   (low-level)      │
└─────────────────┘    on    └────────────────────┘
To test OrderService, you MUST have MySQL running.
To swap to Postgres, you MUST change OrderService.

GOOD: Both depend on abstraction
┌─────────────────┐          ┌────────────────────┐
│  OrderService   │ ──────→  │  <<interface>>     │
│  (high-level)   │  depends │  IDatabase         │
└─────────────────┘    on    └─────────┬──────────┘
                                       │ implements
                              ┌────────┴────────┐
                              │                 │
                       MySQLDatabase    PostgresDB
                       (low-level)      (low-level)
```

---

## Files in This Module

| File | Principle | Key example |
|------|-----------|-------------|
| `01_single_responsibility.py` | SRP | UserService split into repo/email/validator |
| `02_open_closed.py` | OCP | Discount calculator without if/elif |
| `03_liskov_substitution.py` | LSP | Rectangle/Square violation + fix |
| `04_interface_segregation.py` | ISP | Printer/Scanner/Fax split |
| `05_dependency_inversion.py` | DIP | OrderService with swappable storage |

---

## Interview Questions

1. **Which SOLID principle does Dependency Injection implement?**
   > DIP. DI is the *mechanism*, DIP is the *principle*.

2. **Does OCP mean you never modify code?**
   > No. It means core logic is protected from changes when adding new features. Bug fixes still require modification.

3. **What's the difference between ISP and SRP?**
   > SRP is about classes (one reason to change). ISP is about interfaces (clients shouldn't depend on methods they don't use).

4. **How do you detect an LSP violation?**
   > If a derived class throws `NotImplementedError`, adds `if isinstance()` checks, or weakens the contract of an override — it's an LSP violation.
