"""
Movie Ticket Booking System — Complete LLD Solution

Patterns: Singleton (BookingService), Factory, Observer, State (ShowSeat),
          Strategy (Pricing), Facade (BookingService)
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum, auto
from typing import Optional
import threading
import uuid


# ─── Enums ────────────────────────────────────────────────────────────────────

class SeatType(Enum):
    STANDARD = auto()
    PREMIUM = auto()
    VIP = auto()


class SeatStatus(Enum):
    AVAILABLE = auto()
    LOCKED = auto()    # selected but not paid — temporary
    BOOKED = auto()    # paid


class BookingStatus(Enum):
    PENDING = auto()    # seats locked, waiting for payment
    CONFIRMED = auto()  # payment done
    CANCELLED = auto()
    EXPIRED = auto()


class PaymentStatus(Enum):
    SUCCESS = auto()
    FAILED = auto()
    REFUNDED = auto()


class PaymentMethod(Enum):
    CREDIT_CARD = auto()
    DEBIT_CARD = auto()
    UPI = auto()
    NET_BANKING = auto()


# ─── Movie ────────────────────────────────────────────────────────────────────

@dataclass
class Movie:
    movie_id: str
    title: str
    duration_minutes: int
    genre: str
    rating: str  # PG, PG-13, R, etc.

    def __repr__(self) -> str:
        return f"Movie({self.title!r}, {self.duration_minutes}min)"


# ─── Seat (physical seat in a screen) ────────────────────────────────────────

@dataclass
class Seat:
    seat_id: str
    row: str        # A, B, C...
    number: int     # 1, 2, 3...
    seat_type: SeatType

    def __repr__(self) -> str:
        return f"{self.row}{self.number}({self.seat_type.name})"


# ─── ShowSeat (seat availability for a specific show) ─────────────────────────

class ShowSeat:
    LOCK_TIMEOUT_MINUTES = 10

    def __init__(self, seat: Seat, price: float):
        self._seat = seat
        self._price = price
        self._status = SeatStatus.AVAILABLE
        self._locked_at: Optional[datetime] = None
        self._locked_by: Optional[str] = None  # user_id
        self._lock = threading.Lock()

    def lock(self, user_id: str) -> bool:
        with self._lock:
            self._release_if_expired()
            if self._status != SeatStatus.AVAILABLE:
                return False
            self._status = SeatStatus.LOCKED
            self._locked_at = datetime.now()
            self._locked_by = user_id
            return True

    def confirm(self, user_id: str) -> bool:
        with self._lock:
            if self._status == SeatStatus.LOCKED and self._locked_by == user_id:
                self._status = SeatStatus.BOOKED
                return True
            return False

    def release(self) -> None:
        with self._lock:
            if self._status != SeatStatus.BOOKED:
                self._status = SeatStatus.AVAILABLE
                self._locked_at = None
                self._locked_by = None

    def _release_if_expired(self) -> None:
        if (self._status == SeatStatus.LOCKED
                and self._locked_at
                and datetime.now() - self._locked_at > timedelta(minutes=self.LOCK_TIMEOUT_MINUTES)):
            self._status = SeatStatus.AVAILABLE
            self._locked_at = None
            self._locked_by = None

    @property
    def seat(self) -> Seat:
        return self._seat

    @property
    def price(self) -> float:
        return self._price

    @property
    def is_available(self) -> bool:
        with self._lock:
            self._release_if_expired()
            return self._status == SeatStatus.AVAILABLE

    @property
    def status(self) -> SeatStatus:
        with self._lock:
            self._release_if_expired()
            return self._status

    def __repr__(self) -> str:
        return f"ShowSeat({self._seat}, ${self._price:.2f}, {self._status.name})"


# ─── Screen ───────────────────────────────────────────────────────────────────

class Screen:
    def __init__(self, screen_id: str, name: str, total_rows: int, seats_per_row: int):
        self.screen_id = screen_id
        self.name = name
        self._seats: list[Seat] = []
        self._build_seats(total_rows, seats_per_row)

    def _build_seats(self, rows: int, per_row: int) -> None:
        for r in range(rows):
            row_char = chr(ord('A') + r)
            seat_type = (
                SeatType.VIP if r < 2
                else SeatType.PREMIUM if r < 5
                else SeatType.STANDARD
            )
            for num in range(1, per_row + 1):
                seat_id = f"{self.screen_id}-{row_char}{num}"
                self._seats.append(Seat(seat_id, row_char, num, seat_type))

    @property
    def seats(self) -> list[Seat]:
        return list(self._seats)

    def __repr__(self) -> str:
        return f"Screen({self.name}, {len(self._seats)} seats)"


# ─── Show ─────────────────────────────────────────────────────────────────────

class PricingStrategy(ABC):
    @abstractmethod
    def price_for(self, seat_type: SeatType, base_price: float) -> float: ...


class StandardPricing(PricingStrategy):
    _multipliers = {
        SeatType.STANDARD: 1.0,
        SeatType.PREMIUM: 1.8,
        SeatType.VIP: 3.0,
    }

    def price_for(self, seat_type: SeatType, base_price: float) -> float:
        return base_price * self._multipliers[seat_type]


class Show:
    def __init__(
        self,
        show_id: str,
        movie: Movie,
        screen: Screen,
        start_time: datetime,
        base_price: float,
        pricing: PricingStrategy = None,
    ):
        self.show_id = show_id
        self.movie = movie
        self.screen = screen
        self.start_time = start_time
        self.end_time = start_time + timedelta(minutes=movie.duration_minutes)
        self._pricing = pricing or StandardPricing()
        self._show_seats: dict[str, ShowSeat] = {
            seat.seat_id: ShowSeat(seat, self._pricing.price_for(seat.seat_type, base_price))
            for seat in screen.seats
        }

    def get_show_seat(self, seat_id: str) -> Optional[ShowSeat]:
        return self._show_seats.get(seat_id)

    def available_seats(self) -> list[ShowSeat]:
        return [ss for ss in self._show_seats.values() if ss.is_available]

    def available_by_type(self, seat_type: SeatType) -> list[ShowSeat]:
        return [ss for ss in self.available_seats() if ss.seat.seat_type == seat_type]

    def __repr__(self) -> str:
        avail = len(self.available_seats())
        total = len(self._show_seats)
        return f"Show({self.movie.title!r}, {self.start_time.strftime('%H:%M')}, {avail}/{total} available)"


# ─── Booking ──────────────────────────────────────────────────────────────────

@dataclass
class Payment:
    payment_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    booking_id: str = ""
    amount: float = 0.0
    method: PaymentMethod = PaymentMethod.CREDIT_CARD
    status: PaymentStatus = PaymentStatus.SUCCESS
    created_at: datetime = field(default_factory=datetime.now)


class Booking:
    EXPIRY_MINUTES = 10

    def __init__(self, user_id: str, show: Show, show_seats: list[ShowSeat]):
        self.booking_id = str(uuid.uuid4())[:8]
        self.user_id = user_id
        self.show = show
        self.show_seats = show_seats
        self.status = BookingStatus.PENDING
        self.total_amount = sum(ss.price for ss in show_seats)
        self.created_at = datetime.now()
        self.expires_at = self.created_at + timedelta(minutes=self.EXPIRY_MINUTES)
        self.payment: Optional[Payment] = None

    @property
    def is_expired(self) -> bool:
        return datetime.now() > self.expires_at and self.status == BookingStatus.PENDING

    def confirm_with_payment(self, payment: Payment) -> bool:
        if self.is_expired:
            self.status = BookingStatus.EXPIRED
            return False
        self.payment = payment
        self.status = BookingStatus.CONFIRMED
        for ss in self.show_seats:
            ss.confirm(self.user_id)
        return True

    def cancel(self) -> Optional[Payment]:
        if self.status not in (BookingStatus.CONFIRMED, BookingStatus.PENDING):
            return None
        self.status = BookingStatus.CANCELLED
        for ss in self.show_seats:
            ss.release()
        if self.payment:
            refund = Payment(
                booking_id=self.booking_id,
                amount=self.total_amount * 0.9,  # 10% cancellation fee
                method=self.payment.method,
                status=PaymentStatus.REFUNDED,
            )
            return refund
        return None

    def __repr__(self) -> str:
        seats = [str(ss.seat) for ss in self.show_seats]
        return f"Booking({self.booking_id}, {self.show.movie.title!r}, seats={seats}, ${self.total_amount:.2f}, {self.status.name})"


# ─── Cinema ───────────────────────────────────────────────────────────────────

class Cinema:
    def __init__(self, cinema_id: str, name: str, city: str):
        self.cinema_id = cinema_id
        self.name = name
        self.city = city
        self._screens: list[Screen] = []
        self._shows: list[Show] = []

    def add_screen(self, screen: Screen) -> None:
        self._screens.append(screen)

    def add_show(self, show: Show) -> None:
        self._shows.append(show)

    def get_shows(self, movie: Optional[Movie] = None, date: Optional[datetime] = None) -> list[Show]:
        shows = list(self._shows)
        if movie:
            shows = [s for s in shows if s.movie.movie_id == movie.movie_id]
        if date:
            shows = [s for s in shows if s.start_time.date() == date.date()]
        return shows

    def __repr__(self) -> str:
        return f"Cinema({self.name!r}, {self.city})"


# ─── Booking Service (Facade + Singleton) ─────────────────────────────────────

class BookingService:
    _instance: Optional["BookingService"] = None
    _lock = threading.Lock()

    def __new__(cls) -> "BookingService":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self._cinemas: list[Cinema] = []
            self._bookings: dict[str, Booking] = {}
            self._booking_lock = threading.Lock()

    @classmethod
    def reset(cls) -> None:
        cls._instance = None

    def register_cinema(self, cinema: Cinema) -> None:
        self._cinemas.append(cinema)

    def search_shows(
        self,
        city: str,
        movie_title: Optional[str] = None,
        date: Optional[datetime] = None,
    ) -> list[tuple[Cinema, Show]]:
        results = []
        for cinema in self._cinemas:
            if cinema.city.lower() != city.lower():
                continue
            movie_filter = None
            if movie_title:
                for show in cinema.get_shows():
                    if movie_title.lower() in show.movie.title.lower():
                        movie_filter = show.movie
                        break
            shows = cinema.get_shows(movie_filter, date)
            for show in shows:
                results.append((cinema, show))
        return results

    def lock_seats(self, show: Show, seat_ids: list[str], user_id: str) -> tuple[bool, str]:
        locked = []
        for seat_id in seat_ids:
            show_seat = show.get_show_seat(seat_id)
            if not show_seat:
                self._release_seats(locked, show, user_id)
                return False, f"Seat {seat_id} not found"
            if not show_seat.lock(user_id):
                self._release_seats(locked, show, user_id)
                return False, f"Seat {seat_id} is not available"
            locked.append(seat_id)
        return True, "Seats locked"

    def _release_seats(self, seat_ids: list[str], show: Show, user_id: str) -> None:
        for sid in seat_ids:
            ss = show.get_show_seat(sid)
            if ss:
                ss.release()

    def create_booking(self, show: Show, seat_ids: list[str], user_id: str) -> Optional[Booking]:
        with self._booking_lock:
            success, msg = self.lock_seats(show, seat_ids, user_id)
            if not success:
                print(f"  Booking failed: {msg}")
                return None

            show_seats = [show.get_show_seat(sid) for sid in seat_ids]
            booking = Booking(user_id, show, show_seats)
            self._bookings[booking.booking_id] = booking
            print(f"  Booking created: {booking}")
            return booking

    def confirm_payment(
        self,
        booking_id: str,
        method: PaymentMethod,
    ) -> Optional[Payment]:
        booking = self._bookings.get(booking_id)
        if not booking:
            print(f"  Booking {booking_id} not found")
            return None
        if booking.is_expired:
            print(f"  Booking {booking_id} has expired")
            booking.status = BookingStatus.EXPIRED
            for ss in booking.show_seats:
                ss.release()
            return None

        payment = Payment(
            booking_id=booking_id,
            amount=booking.total_amount,
            method=method,
            status=PaymentStatus.SUCCESS,
        )
        if booking.confirm_with_payment(payment):
            print(f"  Payment confirmed: {payment}")
            return payment
        return None

    def cancel_booking(self, booking_id: str) -> Optional[Payment]:
        booking = self._bookings.get(booking_id)
        if not booking:
            print(f"  Booking {booking_id} not found")
            return None
        refund = booking.cancel()
        if refund:
            print(f"  Refund issued: ${refund.amount:.2f}")
        return refund

    def get_booking(self, booking_id: str) -> Optional[Booking]:
        return self._bookings.get(booking_id)


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Setup
    BookingService.reset()
    service = BookingService()

    # Movies
    inception = Movie("M001", "Inception", 148, "Sci-Fi", "PG-13")
    avengers = Movie("M002", "Avengers: Endgame", 182, "Action", "PG-13")

    # Cinema
    pvr = Cinema("C001", "PVR Cinemas", "Mumbai")
    screen1 = Screen("S001", "Audi 1", total_rows=8, seats_per_row=10)
    pvr.add_screen(screen1)

    today = datetime.now().replace(hour=18, minute=0, second=0, microsecond=0)
    show1 = Show("SH001", inception, screen1, today, base_price=200.0)
    show2 = Show("SH002", avengers, screen1, today.replace(hour=21), base_price=250.0)
    pvr.add_show(show1)
    pvr.add_show(show2)

    service.register_cinema(pvr)

    print("=== Search Shows ===")
    results = service.search_shows("Mumbai", "Inception")
    for cinema, show in results:
        print(f"  {cinema.name}: {show}")
        available = show.available_by_type(SeatType.VIP)
        print(f"  VIP seats available: {len(available)}")

    print("\n=== Book Seats ===")
    # Get some seat IDs
    vip_seats = show1.available_by_type(SeatType.VIP)[:2]
    seat_ids = [ss.seat.seat_id for ss in vip_seats]
    print(f"Booking seats: {seat_ids}")

    booking = service.create_booking(show1, seat_ids, "user_alice")
    print(f"Booking: {booking}")

    print("\n=== Concurrent Booking Attempt ===")
    booking2 = service.create_booking(show1, seat_ids, "user_bob")
    if not booking2:
        print("  Concurrent booking correctly rejected!")

    print("\n=== Confirm Payment ===")
    payment = service.confirm_payment(booking.booking_id, PaymentMethod.CREDIT_CARD)
    print(f"  Final booking: {service.get_booking(booking.booking_id)}")

    print("\n=== Cancel Booking ===")
    std_seats = show2.available_by_type(SeatType.STANDARD)[:3]
    seat_ids2 = [ss.seat.seat_id for ss in std_seats]
    booking3 = service.create_booking(show2, seat_ids2, "user_carol")
    service.confirm_payment(booking3.booking_id, PaymentMethod.UPI)
    refund = service.cancel_booking(booking3.booking_id)
    print(f"  Cancellation status: {service.get_booking(booking3.booking_id).status.name}")

    print("\n=== Available seats after all operations ===")
    print(f"  Show 1 available: {len(show1.available_seats())}")
    print(f"  Show 2 available: {len(show2.available_seats())}")
