# Low Level Design (LLD) Course
### From Beginner to Senior Engineer Interview-Ready

---

## What is Low Level Design?

Low Level Design (LLD) is about translating high-level requirements into **detailed class structures, interfaces, and interactions** that developers can directly implement. Unlike High Level Design (HLD), which focuses on system architecture (servers, databases, load balancers), LLD focuses on:

- How classes are structured
- How objects communicate
- Which design patterns to apply
- How to make code maintainable, extensible, and testable

In senior engineer interviews, LLD rounds test your ability to:
1. Model a real-world problem as classes and relationships
2. Apply design principles (SOLID, DRY, KISS)
3. Choose appropriate design patterns
4. Write clean, working code under time pressure

---

## Course Structure

```
lld-course/
├── 01_oop/                     ← Start here (Foundations)
├── 02_solid_principles/        ← Most important for interviews
├── 03_design_principles/       ← DRY, KISS, YAGNI
├── 04_relationships/           ← Association, Aggregation, Composition
├── 05_creational_patterns/     ← Singleton, Factory, Builder, etc.
├── 06_structural_patterns/     ← Adapter, Decorator, Proxy, etc.
├── 07_behavioral_patterns/     ← Observer, Strategy, State, etc.
├── 08_advanced_concepts/       ← DI, Coupling, Cohesion
└── problems/
    ├── easy/                   ← Parking Lot, Library, Vending Machine
    ├── medium/                 ← ATM, Chess, Elevator
    └── hard/                   ← Movie Booking, Ride Share, Food Delivery
```

---

## Learning Path

### Phase 1 — Foundations (Weeks 1-2)
1. `01_oop` — Master the 4 pillars
2. `02_solid_principles` — The most asked concepts in interviews
3. `03_design_principles` — DRY, KISS, YAGNI
4. `04_relationships` — How classes relate to each other

### Phase 2 — Design Patterns (Weeks 3-4)
5. `05_creational_patterns` — How objects are created
6. `06_structural_patterns` — How classes are composed
7. `07_behavioral_patterns` — How objects communicate

### Phase 3 — Advanced (Week 5)
8. `08_advanced_concepts` — Dependency Injection, Coupling/Cohesion

### Phase 4 — Practice Problems (Weeks 6-8)
9. `problems/easy` — Build confidence
10. `problems/medium` — Interview-level difficulty
11. `problems/hard` — Senior engineer benchmark

---

## Interview Strategy

### What interviewers look for:
1. **Clarity of thought** — Can you break down a problem into entities?
2. **OOP application** — Are your classes well-encapsulated?
3. **SOLID adherence** — Does adding a feature require minimal changes?
4. **Pattern recognition** — Do you know when to apply a pattern?
5. **Extensibility** — Can your design handle new requirements?

### The 5-step approach for LLD interviews:
```
Step 1: Clarify requirements (5 min)
         → Ask about scale, actors, core use cases

Step 2: Identify entities/nouns (5 min)
         → These become your classes

Step 3: Define relationships (5 min)
         → Inheritance? Composition? Association?

Step 4: Define interfaces and abstract classes (5 min)
         → What contracts exist?

Step 5: Implement core classes (15-20 min)
         → Write working code for 2-3 key classes
```

---

## Language

All code examples are in **Python 3.10+** using:
- `ABC` and `abstractmethod` for interfaces
- `dataclasses` where appropriate
- Type hints throughout
- `__slots__` for performance-sensitive classes when relevant

---

## Prerequisites
- Basic Python (functions, classes, loops)
- No prior design pattern knowledge needed
