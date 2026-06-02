# Module 1: Object-Oriented Programming (OOP)

## The 4 Pillars of OOP

OOP organizes code around **objects** (data + behavior) rather than procedures. Every senior engineer must nail these — they are the foundation everything else builds on.

---

## 1. Encapsulation

**Definition:** Bundling data (attributes) and the methods that operate on that data into a single unit (class), and **restricting direct access** to some components.

**Why it matters:** Prevents external code from putting an object into an invalid state.

```
┌─────────────────────────────────┐
│           BankAccount           │
├─────────────────────────────────┤
│  - _balance: float  (private)   │
│  - _owner: str      (private)   │
├─────────────────────────────────┤
│  + deposit(amount)  (public)    │
│  + withdraw(amount) (public)    │
│  + get_balance()    (public)    │
└─────────────────────────────────┘
         ↑
  External code can only interact
  through public methods — the
  internal state is protected.
```

**Interview angle:** "How do you prevent invalid state?" → Encapsulation with validation in setters.

---

## 2. Abstraction

**Definition:** Hiding complex implementation details and exposing only the **essential interface** to the user.

**Why it matters:** Reduces complexity; callers don't need to know HOW something works, only WHAT it does.

```
                  <<abstract>>
              ┌────────────────┐
              │   Shape        │
              ├────────────────┤
              │ + area()       │  ← abstract: no implementation
              │ + perimeter()  │  ← abstract: no implementation
              └────────┬───────┘
                       │
          ┌────────────┼────────────┐
          │            │            │
   ┌──────┴──┐  ┌──────┴──┐  ┌─────┴───┐
   │ Circle  │  │Rectangle│  │Triangle │
   ├─────────┤  ├─────────┤  ├─────────┤
   │area()   │  │area()   │  │area()   │
   │perim()  │  │perim()  │  │perim()  │
   └─────────┘  └─────────┘  └─────────┘
```

**Interview angle:** Use `ABC` + `@abstractmethod` in Python to enforce contracts.

---

## 3. Inheritance

**Definition:** A class (child) **inherits** attributes and methods from another class (parent), enabling code reuse and establishing IS-A relationships.

**Why it matters:** Avoids code duplication; establishes type hierarchies.

```
          ┌─────────────────┐
          │    Animal       │
          ├─────────────────┤
          │ name: str       │
          │ sound: str      │
          ├─────────────────┤
          │ speak()         │
          │ move()          │
          └────────┬────────┘
                   │  IS-A
          ┌────────┼────────┐
          │                 │
   ┌──────┴──┐         ┌────┴────┐
   │   Dog   │         │   Cat   │
   ├─────────┤         ├─────────┤
   │ breed   │         │ indoor  │
   ├─────────┤         ├─────────┤
   │ fetch() │         │ purr()  │
   └─────────┘         └─────────┘
```

**Prefer composition over inheritance** when the relationship is HAS-A, not IS-A.

```
IS-A  → use inheritance   (Dog IS-A Animal ✓)
HAS-A → use composition   (Car HAS-A Engine ✓, not Car IS-A Engine ✗)
```

---

## 4. Polymorphism

**Definition:** The ability of different objects to respond to the **same interface** in different ways.

Two types:
- **Compile-time (overloading)** — Python handles via default args
- **Runtime (overriding)** — The most important for LLD

```
┌──────────────────────────────────────────┐
│                                          │
│   shapes = [Circle(), Rectangle(), ...]  │
│                                          │
│   for shape in shapes:                   │
│       shape.area()   ← same call,        │
│                        different result  │
└──────────────────────────────────────────┘

     Circle.area()     → π × r²
     Rectangle.area()  → w × h
     Triangle.area()   → ½ × b × h
```

**Interview angle:** Polymorphism is what makes Strategy, State, and Command patterns work. Without it, you'd need `if/elif` chains — a major code smell.

---

## Relationships Between the 4 Pillars

```
Encapsulation ──→ Protects state (HOW data is stored)
Abstraction   ──→ Simplifies interface (WHAT is exposed)
Inheritance   ──→ Reuses code (WHO shares behavior)
Polymorphism  ──→ Flexible behavior (HOW it behaves at runtime)
```

---

## Files in This Module

| File | Concept |
|------|---------|
| `01_encapsulation.py` | Private attributes, getters/setters, validation |
| `02_abstraction.py` | ABC, abstract methods, concrete implementations |
| `03_inheritance.py` | Single, multi-level inheritance; `super()` |
| `04_polymorphism.py` | Method overriding, duck typing, runtime dispatch |

---

## Common Interview Questions

1. What is the difference between abstraction and encapsulation?
   > Encapsulation = **hiding data** (internal state). Abstraction = **hiding complexity** (implementation details).

2. When would you prefer composition over inheritance?
   > When the relationship is HAS-A (not IS-A), or when you need to change behavior at runtime, or when the class hierarchy would become too deep.

3. What is duck typing in Python?
   > If an object has the right methods, Python treats it as the right type — no formal `implements` keyword needed. This gives polymorphism without strict class hierarchies.
