# LLD Problem: Movie Ticket Booking System

**Difficulty:** Hard  
**Patterns used:** Singleton, Factory, Observer, Strategy, State, Facade

---

## Problem Statement

Design a movie ticket booking system (like BookMyShow) that supports:
1. Multiple cinemas with multiple screens and shows
2. Seat selection with seat types (standard, premium, VIP)
3. Concurrent booking prevention (two users can't book same seat)
4. Payment processing
5. Booking confirmation with tickets
6. Cancellation and refunds
7. Search shows by movie/city/date

---

## Clarifying Questions (ask in interview)

1. Single city or multiple cities?
2. How long is a booking held before payment? (seat lock)
3. Partial refund on cancellation?
4. Can seats be rebooked after cancellation?
5. Do we need waitlist functionality?

---

## Class Diagram

```
BookingService (Facade, Singleton)
│ + search_shows(movie, city, date)
│ + book_seats(show_id, seat_ids, user)
│ + cancel_booking(booking_id)
│ + confirm_payment(booking_id, payment)

Cinema
│ - cinema_id, name, city
│ - screens: list[Screen]

Screen
│ - screen_id, name
│ - seats: list[Seat]
│ - shows: list[Show]

Show
│ - show_id, movie, screen
│ - start_time, end_time
│ - seat_map: dict[str, ShowSeat]

Movie
│ - movie_id, title, duration_mins
│ - genre, rating

Seat (in screen)
│ - seat_id, row, col
│ - type: SeatType (STANDARD/PREMIUM/VIP)

ShowSeat (seat in specific show)
│ - seat, price
│ - status: AVAILABLE/LOCKED/BOOKED

Booking
│ - booking_id, user, show
│ - seats: list[ShowSeat]
│ - status: PENDING/CONFIRMED/CANCELLED
│ - total_amount, created_at
│ - expires_at (lock timeout)

Payment
│ - payment_id, booking_id, amount
│ - method: PaymentMethod
│ - status: SUCCESS/FAILED/REFUNDED
```

---

## Key Design Decisions

1. **Seat locking:** When user selects seats, lock them for N minutes (PENDING state). If payment not done → release.
2. **Concurrency:** Use threading locks to prevent double booking.
3. **Pricing:** Strategy pattern — VIP 3x, Premium 2x, Standard 1x base price.
4. **Search:** Index shows by city + date for fast lookup.

---

## Solution

See `solution.py`
