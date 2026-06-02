"""
Library Management System — Complete LLD Solution
"""

from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum, auto
from typing import Optional
from collections import deque
import uuid


# ─── Enums ────────────────────────────────────────────────────────────────────

class BookCopyState(Enum):
    AVAILABLE = auto()
    CHECKED_OUT = auto()
    RESERVED = auto()
    LOST = auto()


class MemberStatus(Enum):
    ACTIVE = auto()
    SUSPENDED = auto()  # too many fines


# ─── Book ─────────────────────────────────────────────────────────────────────

@dataclass
class Book:
    isbn: str
    title: str
    author: str
    genre: str
    year: int
    copies: list["BookCopy"] = field(default_factory=list)

    def add_copy(self) -> "BookCopy":
        copy = BookCopy(
            copy_id=f"{self.isbn}-{len(self.copies) + 1:03d}",
            book=self,
        )
        self.copies.append(copy)
        return copy

    def available_copies(self) -> list["BookCopy"]:
        return [c for c in self.copies if c.state == BookCopyState.AVAILABLE]

    def __repr__(self) -> str:
        available = len(self.available_copies())
        return f"Book({self.isbn!r}, {self.title!r}, {available}/{len(self.copies)} available)"


class BookCopy:
    def __init__(self, copy_id: str, book: Book):
        self.copy_id = copy_id
        self.book = book
        self.state = BookCopyState.AVAILABLE
        self._reservation_queue: deque["Member"] = deque()

    def reserve(self, member: "Member") -> None:
        if member not in self._reservation_queue:
            self._reservation_queue.append(member)

    def next_reservation(self) -> Optional["Member"]:
        return self._reservation_queue.popleft() if self._reservation_queue else None

    def has_reservations(self) -> bool:
        return len(self._reservation_queue) > 0

    def __repr__(self) -> str:
        return f"BookCopy({self.copy_id}, {self.state.name})"


# ─── Member ───────────────────────────────────────────────────────────────────

class Member:
    MAX_BOOKS = 5
    FINE_SUSPENSION_THRESHOLD = 25.0

    def __init__(self, member_id: str, name: str, email: str):
        self.member_id = member_id
        self.name = name
        self.email = email
        self.status = MemberStatus.ACTIVE
        self._active_loans: dict[str, "BookLoan"] = {}  # copy_id → loan
        self._loan_history: list["BookLoan"] = []
        self._outstanding_fines: float = 0.0

    def can_checkout(self) -> bool:
        return (
            self.status == MemberStatus.ACTIVE
            and len(self._active_loans) < self.MAX_BOOKS
            and self._outstanding_fines < self.FINE_SUSPENSION_THRESHOLD
        )

    def add_loan(self, loan: "BookLoan") -> None:
        self._active_loans[loan.book_copy.copy_id] = loan

    def complete_loan(self, loan: "BookLoan") -> None:
        self._active_loans.pop(loan.book_copy.copy_id, None)
        self._loan_history.append(loan)

    def add_fine(self, amount: float) -> None:
        self._outstanding_fines += amount
        if self._outstanding_fines >= self.FINE_SUSPENSION_THRESHOLD:
            self.status = MemberStatus.SUSPENDED
            print(f"  [Member] {self.name} SUSPENDED (fines: ${self._outstanding_fines:.2f})")

    def pay_fine(self, amount: float) -> float:
        paid = min(amount, self._outstanding_fines)
        self._outstanding_fines -= paid
        if self._outstanding_fines < self.FINE_SUSPENSION_THRESHOLD:
            self.status = MemberStatus.ACTIVE
        return paid

    @property
    def outstanding_fines(self) -> float:
        return self._outstanding_fines

    @property
    def active_loans(self) -> list["BookLoan"]:
        return list(self._active_loans.values())

    def __repr__(self) -> str:
        return f"Member({self.member_id}, {self.name}, loans={len(self._active_loans)})"


# ─── BookLoan ─────────────────────────────────────────────────────────────────

class BookLoan:
    CHECKOUT_DAYS = 14
    FINE_PER_DAY = 0.50

    def __init__(self, member: Member, book_copy: BookCopy):
        self.loan_id = str(uuid.uuid4())[:8]
        self.member = member
        self.book_copy = book_copy
        self.checkout_date = datetime.now()
        self.due_date = self.checkout_date + timedelta(days=self.CHECKOUT_DAYS)
        self.return_date: Optional[datetime] = None
        self.fine: float = 0.0

    def calculate_fine(self, return_date: Optional[datetime] = None) -> float:
        check_date = return_date or datetime.now()
        if check_date > self.due_date:
            overdue_days = (check_date - self.due_date).days
            return overdue_days * self.FINE_PER_DAY
        return 0.0

    def is_overdue(self) -> bool:
        return datetime.now() > self.due_date and self.return_date is None

    @property
    def is_active(self) -> bool:
        return self.return_date is None

    def __repr__(self) -> str:
        status = "ACTIVE" if self.is_active else "RETURNED"
        return f"Loan({self.loan_id}, {self.book_copy.copy_id}, {status})"


# ─── Book Catalog ──────────────────────────────────────────────────────────────

class BookCatalog:
    def __init__(self):
        self._books: dict[str, Book] = {}  # isbn → Book

    def add_book(self, book: Book, num_copies: int = 1) -> None:
        if book.isbn not in self._books:
            self._books[book.isbn] = book
        for _ in range(num_copies):
            self._books[book.isbn].add_copy()
        print(f"  Added {num_copies} cop(ies) of: {book.title}")

    def remove_book(self, isbn: str) -> None:
        if isbn in self._books:
            del self._books[isbn]

    def find_by_isbn(self, isbn: str) -> Optional[Book]:
        return self._books.get(isbn)

    def search_by_title(self, query: str) -> list[Book]:
        q = query.lower()
        return [b for b in self._books.values() if q in b.title.lower()]

    def search_by_author(self, query: str) -> list[Book]:
        q = query.lower()
        return [b for b in self._books.values() if q in b.author.lower()]

    def search_by_genre(self, genre: str) -> list[Book]:
        return [b for b in self._books.values() if b.genre.lower() == genre.lower()]

    def get_all_available(self) -> list[Book]:
        return [b for b in self._books.values() if b.available_copies()]


# ─── Library (Main Service) ───────────────────────────────────────────────────

class Library:
    def __init__(self, name: str):
        self.name = name
        self.catalog = BookCatalog()
        self._members: dict[str, Member] = {}

    def register_member(self, name: str, email: str) -> Member:
        member_id = f"M{len(self._members) + 1:04d}"
        member = Member(member_id, name, email)
        self._members[member_id] = member
        print(f"  Registered member: {member}")
        return member

    def checkout(self, member: Member, isbn: str) -> Optional[BookLoan]:
        if not member.can_checkout():
            if member.status == MemberStatus.SUSPENDED:
                print(f"  Member {member.name} is SUSPENDED")
            else:
                print(f"  Member {member.name} at checkout limit or has fines")
            return None

        book = self.catalog.find_by_isbn(isbn)
        if not book:
            print(f"  Book {isbn} not found")
            return None

        available = book.available_copies()
        if not available:
            print(f"  No copies available for '{book.title}'")
            return None

        copy = available[0]
        copy.state = BookCopyState.CHECKED_OUT
        loan = BookLoan(member, copy)
        member.add_loan(loan)
        print(f"  Checked out: '{book.title}' → {member.name} (due {loan.due_date.date()})")
        return loan

    def return_book(self, loan: BookLoan) -> float:
        if not loan.is_active:
            print(f"  Loan {loan.loan_id} already returned")
            return 0.0

        return_date = datetime.now()
        fine = loan.calculate_fine(return_date)
        loan.return_date = return_date
        loan.fine = fine

        if fine > 0:
            print(f"  Overdue fine: ${fine:.2f}")
            loan.member.add_fine(fine)

        copy = loan.book_copy
        loan.member.complete_loan(loan)

        # Check if anyone reserved this copy
        next_member = copy.next_reservation()
        if next_member:
            copy.state = BookCopyState.RESERVED
            print(f"  Copy reserved for: {next_member.name}")
        else:
            copy.state = BookCopyState.AVAILABLE

        print(f"  Returned: '{copy.book.title}' by {loan.member.name}")
        return fine

    def reserve(self, member: Member, isbn: str) -> bool:
        book = self.catalog.find_by_isbn(isbn)
        if not book:
            print(f"  Book {isbn} not found")
            return False

        if book.available_copies():
            print(f"  Book is available — check it out directly")
            return False

        for copy in book.copies:
            if copy.state == BookCopyState.CHECKED_OUT:
                copy.reserve(member)
                print(f"  Reserved '{book.title}' for {member.name}")
                return True

        return False

    def get_overdue_loans(self) -> list[BookLoan]:
        overdue = []
        for member in self._members.values():
            for loan in member.active_loans:
                if loan.is_overdue():
                    overdue.append(loan)
        return overdue

    def report(self) -> None:
        total_books = sum(len(b.copies) for b in self.catalog._books.values())
        available = sum(len(b.available_copies()) for b in self.catalog._books.values())
        print(f"\n=== {self.name} Report ===")
        print(f"  Books: {len(self.catalog._books)} titles, {total_books} copies, {available} available")
        print(f"  Members: {len(self._members)}")
        overdue = self.get_overdue_loans()
        print(f"  Overdue loans: {len(overdue)}")


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    lib = Library("City Library")

    print("=== Setup: Adding Books ===")
    book1 = Book("978-0-13-110362", "Clean Code", "Robert Martin", "Programming", 2008)
    book2 = Book("978-0-20-163361", "Design Patterns", "Gang of Four", "Programming", 1994)
    book3 = Book("978-0-13-235088", "The Pragmatic Programmer", "Hunt & Thomas", "Programming", 1999)

    lib.catalog.add_book(book1, num_copies=2)
    lib.catalog.add_book(book2, num_copies=1)
    lib.catalog.add_book(book3, num_copies=3)

    print("\n=== Register Members ===")
    alice = lib.register_member("Alice", "alice@example.com")
    bob = lib.register_member("Bob", "bob@example.com")
    carol = lib.register_member("Carol", "carol@example.com")

    print("\n=== Checkout Books ===")
    loan1 = lib.checkout(alice, "978-0-13-110362")  # Clean Code
    loan2 = lib.checkout(bob, "978-0-13-110362")    # Clean Code (2nd copy)
    loan3 = lib.checkout(carol, "978-0-20-163361")  # Design Patterns

    print("\n=== Try to checkout unavailable book ===")
    loan4 = lib.checkout(alice, "978-0-20-163361")  # No copies left

    print("\n=== Reserve ===")
    lib.reserve(alice, "978-0-20-163361")

    print("\n=== Return Books ===")
    lib.return_book(loan1)
    lib.return_book(loan3)  # triggers Alice's reservation

    print("\n=== Search ===")
    results = lib.catalog.search_by_author("robert")
    print(f"Search 'robert': {results}")

    print("\n=== Library Report ===")
    lib.report()
