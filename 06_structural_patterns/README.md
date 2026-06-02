# Module 6: Structural Design Patterns

Structural patterns deal with **how classes and objects are composed** to form larger structures while keeping them flexible and efficient.

---

## The 7 Structural Patterns

```
┌─────────────┬───────────────────────────────────────────────────────────┐
│ Pattern     │ Intent                                                    │
├─────────────┼───────────────────────────────────────────────────────────┤
│ Adapter     │ Make incompatible interfaces work together                │
│ Bridge      │ Decouple abstraction from implementation                  │
│ Composite   │ Treat individual objects and groups uniformly             │
│ Decorator   │ Add behavior to objects without changing their class      │
│ Facade      │ Simplified interface to a complex subsystem               │
│ Flyweight   │ Share fine-grained objects to reduce memory               │
│ Proxy       │ Control access to another object                          │
└─────────────┴───────────────────────────────────────────────────────────┘
```

---

## Adapter

> Converts one interface to another that clients expect. Like a power adapter.

```
Client ──→ Target Interface ←─ Adapter ──→ Adaptee
           (what client expects)           (what we have)
```

**When to use:** Integrating third-party libraries, legacy code, or incompatible APIs.

---

## Bridge

> Separates an abstraction from its implementation so both can vary independently.

```
Abstraction ──────────→ Implementor (interface)
    │                         ↑
    │                  ┌──────┴──────┐
  RefinedAbstraction   Impl A       Impl B
```

**When to use:** When you have a class that can vary in two independent dimensions (e.g., Shape × Color, Device × RemoteControl).

---

## Composite

> Treats leaf objects and composite objects (groups) the **same way** through a common interface.

```
Component (interface)
├── Leaf (no children)
└── Composite (has children: list[Component])
    ├── Leaf
    ├── Leaf
    └── Composite
        └── Leaf
```

**When to use:** File systems (files/folders), UI component trees, organization charts, menus.

---

## Decorator

> Wraps an object to add new behavior **dynamically**, without changing the original class.

```
Component (interface)
    ↑
ConcreteComponent         Decorator (wraps Component)
(core behavior)               ↑
                      DecoratorA  DecoratorB
                      (adds A)    (adds B)

Stack decorators:
  Component → DecoratorA → DecoratorB → Result
```

**When to use:** Middleware, logging wrappers, caching layers, I/O streams, auth checks.

---

## Facade

> Provides a simplified interface to a complex subsystem.

```
Client ──→ Facade ──→ SubsystemA
                  ──→ SubsystemB
                  ──→ SubsystemC

Client doesn't know about the subsystems.
Facade orchestrates them.
```

**When to use:** API gateways, SDK wrappers, simplified interfaces for complex libraries.

---

## Flyweight

> Share common state (intrinsic) across many objects to reduce memory.

```
object = (intrinsic state) + (extrinsic state)
         ↑                   ↑
       SHARED              UNIQUE per instance
       (stored once)       (passed in by caller)

1,000,000 tree objects → 1,000,000 x (x, y, color, texture)
With Flyweight       → 10 TreeType objects (color, texture) SHARED
                       + 1,000,000 x (x, y, treeType reference)
```

**When to use:** When you need vast numbers of similar objects (game particles, text characters, map tiles).

---

## Proxy

> Controls access to another object. Same interface as the real object.

```
Client ──→ Proxy ──→ RealSubject
           (controls access, adds behavior before/after)
```

**Types:**
- **Virtual proxy** — lazy initialization (create expensive object only when needed)
- **Protection proxy** — access control / authorization
- **Caching proxy** — cache results of expensive operations
- **Remote proxy** — represents an object in another process/machine
- **Logging proxy** — log calls transparently

---

## Interview Frequency

```
Decorator  ★★★★★  (middleware, logging, auth — asked constantly)
Facade     ★★★★★  (every complex system needs one)
Proxy      ★★★★☆  (lazy init, caching, auth proxy)
Adapter    ★★★★☆  (third-party integration)
Composite  ★★★☆☆  (file systems, UI trees)
Bridge     ★★☆☆☆  (less common, but elegant)
Flyweight  ★★☆☆☆  (memory optimization scenarios)
```

---

## Files in This Module

| File | Pattern |
|------|---------|
| `01_adapter.py` | Adapter |
| `02_decorator.py` | Decorator |
| `03_facade.py` | Facade |
| `04_proxy.py` | Proxy (virtual, protection, caching) |
| `05_composite.py` | Composite |
| `06_bridge.py` | Bridge |
| `07_flyweight.py` | Flyweight |
