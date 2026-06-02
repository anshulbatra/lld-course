# Module 4: Class Relationships

Understanding relationships is critical for drawing class diagrams in interviews. Every relationship has a specific meaning and maps to a specific code pattern.

---

## The Three Core Relationships

```
Association   →  "uses"        (weakest)
Aggregation   →  "has"         (medium)  
Composition   →  "owns"        (strongest)
```

Plus:
```
Inheritance   →  "is-a"
Realization   →  "implements"  (class implements interface)
Dependency    →  "depends on"  (uses briefly, not a field)
```

---

## 1. Association

> Class A *uses* Class B, but neither owns the other. Both exist independently.

```
┌─────────┐           ┌─────────┐
│ Doctor  │ ────────→ │ Patient │
└─────────┘  treats   └─────────┘

Both Doctor and Patient exist independently.
A doctor can treat many patients.
A patient can be treated by many doctors.
```

**In code:** One class holds a reference to another (usually as a parameter or attribute), but doesn't create or destroy it.

**Multiplicity examples:**
```
Teacher ──── Student     (1 teacher, many students)
Order   ──── Product     (many orders, many products)
User    ──── Role        (many users, many roles)
```

---

## 2. Aggregation (weak "has-a")

> Class A *has* Class B. B can exist without A.

```
┌─────────────┐          ┌──────────┐
│  Department │ ◇──────→ │ Employee │
└─────────────┘  1..*    └──────────┘

Department "has" Employees.
But if the Department is dissolved, employees still exist.
An employee can belong to multiple departments.
```

**In code:** The contained object is **passed in** (not created inside the containing class). The outer class holds a reference, but doesn't own the lifecycle.

```python
class Department:
    def __init__(self, name: str, employees: list[Employee]):
        self.employees = employees  # passed in, not created here
```

---

## 3. Composition (strong "has-a", "owns")

> Class A *owns* Class B. B **cannot exist** without A.

```
┌──────────┐          ┌────────────┐
│  House   │ ◆──────→ │    Room    │
└──────────┘  1..*    └────────────┘

House "owns" Rooms.
If the House is destroyed, the Rooms are destroyed too.
A Room cannot exist outside of a House.
```

**In code:** The contained object is **created inside** the containing class. When the outer object dies, so does the inner.

```python
class House:
    def __init__(self, num_rooms: int):
        self._rooms = [Room() for _ in range(num_rooms)]  # created here
        # Rooms exist ONLY as long as House exists
```

---

## Aggregation vs Composition: The Key Test

```
Ask: "Can the part exist without the whole?"

Yes → Aggregation  (employee exists without the department)
No  → Composition  (room cannot exist without the house)

More examples:
  Car HAS Engine      → Composition  (engine is part of car)
  Library HAS Books   → Aggregation  (books exist beyond library)
  Order HAS OrderLine → Composition  (line has no meaning without order)
  Team HAS Players    → Aggregation  (player can join another team)
  Human HAS Heart     → Composition  (heart doesn't exist outside body)
```

---

## UML Notation Quick Reference

```
Inheritance:    A ──────▷  B        (A extends B, hollow arrow)
Realization:    A ----▷  <<I>>      (A implements I, dashed hollow)
Association:    A ──────→  B        (A uses B, open arrow)
Aggregation:    A ──◇──→  B        (A has B, hollow diamond)
Composition:    A ──◆──→  B        (A owns B, filled diamond)
Dependency:     A - - - → B        (A depends on B momentarily)
```

---

## Files in This Module

| File | Topic |
|------|-------|
| `01_association_aggregation_composition.py` | All three with real examples |
