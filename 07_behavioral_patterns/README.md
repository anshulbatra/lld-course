# Module 7: Behavioral Design Patterns

Behavioral patterns deal with **how objects communicate and collaborate** — the assignment of responsibilities between objects and the algorithms they use.

---

## The 10 Behavioral Patterns

```
┌──────────────────────┬────────────────────────────────────────────────────────┐
│ Pattern              │ Intent                                                 │
├──────────────────────┼────────────────────────────────────────────────────────┤
│ Observer             │ Notify multiple objects when state changes             │
│ Strategy             │ Define family of algorithms, make them interchangeable │
│ Command              │ Encapsulate requests as objects (undo, queue)          │
│ State                │ Object changes behavior when its state changes         │
│ Template Method      │ Define skeleton of an algorithm; defer steps to subclass│
│ Chain of Responsibility│ Pass request along a chain until handled             │
│ Iterator             │ Sequential access to collection elements               │
│ Mediator             │ Object that coordinates communication between others   │
│ Memento              │ Capture and restore object state (undo)                │
│ Visitor              │ Add operations to objects without changing their class  │
└──────────────────────┴────────────────────────────────────────────────────────┘
```

---

## Observer

> Define a one-to-many dependency: when one object changes, all dependents are notified.

```
Subject (Observable)
├── attach(Observer)
├── detach(Observer)
└── notify()  → calls update() on all observers

     ┌─────────┐
     │ Subject │──────→ [Observer1, Observer2, Observer3]
     └─────────┘  notify   (all get notified on state change)
```

**When to use:** Event systems, MVC (Model → View), pub/sub systems, real-time data feeds.

---

## Strategy

> Define a family of algorithms, encapsulate each one, and make them interchangeable.

```
Context ──────────→ Strategy (interface)
                          ↑
               ┌──────────┼──────────┐
          StrategyA   StrategyB   StrategyC
```

**When to use:** Sorting algorithms, payment methods, routing algorithms, compression.

---

## Command

> Encapsulate a request as an object, allowing undo, queue, and log.

```
Invoker ──→ Command (interface) ──→ Receiver
               execute()
               undo()
```

**When to use:** Undo/redo, transaction management, task queues, GUI buttons.

---

## State

> Allow an object to change behavior when its internal state changes (appears to change class).

```
Context ──────→ State (interface)
                    ↑
        ┌───────────┼───────────┐
     StateA       StateB     StateC
   (handles       (handles   (handles
    events)        events)    events)
```

**When to use:** Order lifecycle (placed→shipped→delivered), ATM states, traffic lights, vending machine.

---

## Template Method

> Define the skeleton of an algorithm; defer some steps to subclasses.

```
AbstractClass
└── template_method()    ← final, defines the sequence
    ├── step1()          ← concrete (common)
    ├── step2()          ← abstract (subclass fills in)
    ├── step3()          ← abstract (subclass fills in)
    └── step4()          ← concrete (common)
```

**When to use:** Report generation, data parsing pipelines, test frameworks, build systems.

---

## Chain of Responsibility

> Pass a request along a chain of handlers until one handles it.

```
Request ──→ Handler1 ──→ Handler2 ──→ Handler3 ──→ (unhandled)
                    (if not handled, pass on)
```

**When to use:** Middleware, approval workflows, event bubbling, logging levels.

---

## Files in This Module

| File | Patterns |
|------|---------|
| `01_observer.py` | Observer (pub/sub, event system) |
| `02_strategy.py` | Strategy |
| `03_command.py` | Command (with undo/redo) |
| `04_state.py` | State (vending machine) |
| `05_template_method.py` | Template Method |
| `06_chain_of_responsibility.py` | Chain of Responsibility |
| `07_mediator.py` | Mediator |
| `08_iterator.py` | Iterator |
| `09_memento.py` | Memento (undo history) |
| `10_visitor.py` | Visitor |

---

## Interview Frequency

```
Observer    ★★★★★  (event systems, MVC — asked in almost every system design)
Strategy    ★★★★★  (interchangeable algorithms)
Command     ★★★★☆  (undo/redo, queues)
State       ★★★★☆  (order/ATM lifecycle)
Template    ★★★☆☆  (data pipelines)
Chain       ★★★☆☆  (middleware, approvals)
Mediator    ★★★☆☆  (chat rooms, UI coordination)
Memento     ★★☆☆☆  (history/undo)
Iterator    ★★☆☆☆  (Python has this built-in)
Visitor     ★★☆☆☆  (type-safe dispatch)
```
