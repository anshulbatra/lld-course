# LLD Problem: Food Delivery System (Swiggy/DoorDash)

**Difficulty:** Hard  
**Patterns used:** Observer, State, Strategy, Facade, Chain of Responsibility

---

## Problem Statement

Design a food delivery system that supports:
1. Multiple restaurants with menus
2. Customer places order from a restaurant
3. Restaurant accepts/rejects order
4. Delivery agent assignment and tracking
5. Order state machine (placed → confirmed → preparing → out_for_delivery → delivered)
6. Rating restaurants and delivery agents
7. Search restaurants by cuisine, rating, delivery time

---

## State Diagram (Order)

```
PLACED → RESTAURANT_ACCEPTED → PREPARING → READY_FOR_PICKUP
       ↓ [rejected]          → OUT_FOR_DELIVERY → DELIVERED
   CANCELLED                               ↓ [issue]
                                        FAILED
```

---

## Key Classes

```
FoodDeliveryService (Facade)
Restaurant (with Menu)
MenuItem
Order (state machine)
DeliveryAgent
Customer
```

---

## Solution

See `solution.py`
