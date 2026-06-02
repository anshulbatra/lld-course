# Module 8: Advanced Concepts

## Dependency Injection, Coupling, Cohesion, and more.

---

## Dependency Injection (DI)

DI is the *mechanism* that implements the Dependency Inversion Principle. Instead of a class creating its own dependencies, they are **passed in from outside**.

```
WITHOUT DI:                    WITH DI:
┌─────────────┐               ┌─────────────┐
│ OrderService│               │ OrderService│
│             │               │             │
│ __init__:   │               │ __init__(db,│
│   db = MySQL│               │  email,     │
│   email =   │               │  logger):   │
│     SMTP()  │               │   self._db  │
└─────────────┘               └──────┬──────┘
       ↓                             │ injected
  Tightly coupled               Dependencies
  Hard to test                  provided by caller
  Hard to swap                  Easy to mock
```

**Three forms of DI:**

```
1. Constructor injection (preferred)
   class Service:
       def __init__(self, dep: IDependency):
           self._dep = dep

2. Method injection (occasional)
   def process(self, dep: IDependency):
       dep.do_thing()

3. Property injection (avoid — harder to track)
   service.dep = MySQLDep()
```

---

## Coupling

**Coupling = degree of interdependence between modules.**

```
High Coupling (bad)                Low Coupling (good)
┌──────┐    ┌──────┐             ┌──────┐  I  ┌──────┐
│  A   │────│  B   │             │  A   │──n──│  B   │
└──────┘    └──────┘             └──────┘  t  └──────┘
                                           e
A knows B's internals                   r  A knows only
A imports B's class directly         f  B's interface
A breaks when B changes           a  A never breaks
                                  c
                                  e
```

**Types of coupling (worst to best):**
```
Content   → A directly accesses B's private data    ★☆☆☆☆ (TERRIBLE)
Common    → A and B share global state              ★★☆☆☆ (BAD)
Control   → A passes flags that control B           ★★★☆☆ (POOR)
Stamp     → A passes more data than B needs         ★★★☆☆ (POOR)
Data      → A passes only what B needs              ★★★★☆ (GOOD)
Message   → A sends messages B subscribes to        ★★★★★ (BEST)
```

---

## Cohesion

**Cohesion = how closely related the responsibilities of a module are.**

```
LOW Cohesion (bad)             HIGH Cohesion (good)
┌──────────────────┐           ┌─────────────┐
│   Utility        │           │   UserAuth  │
│ - send_email()   │           │ - login()   │
│ - format_date()  │           │ - logout()  │
│ - parse_xml()    │           │ - validate()│
│ - hash_password()│           └─────────────┘
│ - sort_list()    │
└──────────────────┘           One clear purpose.
Everything dumped               Everything related.
in one class.
```

**Rule:** High cohesion + low coupling = well-designed module.

---

## Law of Demeter (LoD)

> "Only talk to your immediate friends. Don't talk to strangers."

```
BAD: Method chaining violates LoD
  user.get_account().get_card().charge(amount)
  # If Card changes, User code breaks!

GOOD:
  user.charge(amount)  # User delegates internally

Each object only calls methods of:
  1. Itself
  2. Objects passed as arguments
  3. Objects it creates
  4. Its direct components (fields)
```

---

## Files in This Module

| File | Topic |
|------|-------|
| `01_dependency_injection.py` | DI containers, all 3 injection forms |
| `02_cohesion_coupling.py` | Practical examples of both concepts |
