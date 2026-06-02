# Module 5: Creational Design Patterns

Creational patterns deal with **object creation mechanisms** — making the system independent of how objects are created, composed, and represented.

---

## The 5 Creational Patterns

```
┌─────────────────┬─────────────────────────────────────────────────────┐
│ Pattern         │ Intent                                              │
├─────────────────┼─────────────────────────────────────────────────────┤
│ Singleton       │ One instance globally                               │
│ Factory Method  │ Subclasses decide which class to instantiate        │
│ Abstract Factory│ Families of related objects without concrete classes │
│ Builder         │ Construct complex objects step by step              │
│ Prototype       │ Clone existing objects                              │
└─────────────────┴─────────────────────────────────────────────────────┘
```

---

## Singleton

> Ensure a class has only **one instance** and provide a global access point.

```
┌─────────────────────────────────┐
│          Database               │
├─────────────────────────────────┤
│  - _instance: Database (static) │
├─────────────────────────────────┤
│  + get_instance(): Database     │
│  + execute(query): list         │
└─────────────────────────────────┘
          ↑              ↑
   Client 1        Client 2
   (same instance every time)
```

**When to use:** Logger, config manager, connection pool, registry.
**Warning:** Singletons are global state — use sparingly, avoid in unit-testable code.

---

## Factory Method

> Define an interface for creating objects, but let **subclasses decide** which class to instantiate.

```
     Creator (abstract)
    ┌──────────────────┐
    │ + create(): P    │ ← factory method (abstract)
    │ + some_op()      │ ← uses the product
    └────────┬─────────┘
             │
    ┌────────┴────────┐
    │                 │
ConcreteCreatorA  ConcreteCreatorB
 + create()        + create()
   → ProductA        → ProductB
```

**When to use:** When you don't know ahead of time which class you'll need, or when subclasses should control creation.

---

## Abstract Factory

> Produce **families of related objects** without specifying their concrete classes.

```
<<interface>>                    <<interface>>
AbstractFactory                  AbstractProductA
+ create_A(): AbstractProductA   + operation_a()
+ create_B(): AbstractProductB
                                 <<interface>>
       ↑              ↑          AbstractProductB
ConcreteFactory1  ConcreteFactory2 + operation_b()
+ create_A() →    + create_A() →
  ProductA1         ProductA2
+ create_B() →    + create_B() →
  ProductB1         ProductB2

Rule: Products from the same factory are compatible with each other.
```

**When to use:** UI themes (dark/light), cross-platform UI widgets, database families (MySQL/Postgres).

---

## Builder

> Construct **complex objects step by step**. The same construction process can create different representations.

```
Director ──────→ Builder (interface)
                     ↑
              ConcreteBuilder
              + set_part_a()
              + set_part_b()
              + build() → Product

Director knows the sequence.
Builder knows how to make each part.
Client gets the finished Product.
```

**When to use:** Objects with many optional parameters (avoid telescoping constructors), SQL query builders, HTTP request builders.

---

## Prototype

> Create new objects by **cloning** an existing object.

```
Prototype (interface)
+ clone() → Prototype
      ↑
ConcretePrototype
+ clone() → deep copy of self

Registry
+ register(name, prototype)
+ get(name) → clone of prototype
```

**When to use:** When object creation is expensive (DB query, file parse), game entities spawned repeatedly, config templates.

---

## Files in This Module

| File | Pattern |
|------|---------|
| `01_singleton.py` | Singleton (thread-safe, Borg variant) |
| `02_factory_method.py` | Factory Method |
| `03_abstract_factory.py` | Abstract Factory |
| `04_builder.py` | Builder (fluent interface) |
| `05_prototype.py` | Prototype + registry |

---

## Interview Frequency

```
Singleton      ★★★★★  (most asked, but also most controversial)
Factory Method ★★★★★  (appears in almost every LLD problem)
Builder        ★★★★☆  (SQL, HTTP, complex objects)
Abstract Factory ★★★☆☆ (UI, cross-platform)
Prototype      ★★☆☆☆  (less common, but good to know)
```
