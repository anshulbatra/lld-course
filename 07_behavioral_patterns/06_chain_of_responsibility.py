"""
Chain of Responsibility Pattern
Pass a request along a chain of handlers.
Each handler decides whether to handle or pass it on.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional
from enum import Enum, auto


# ─── Abstract Handler ────────────────────────────────────────────────────────

class Handler(ABC):
    def __init__(self):
        self._next: Optional["Handler"] = None

    def set_next(self, handler: "Handler") -> "Handler":
        """Chain setup — returns handler for fluent chaining."""
        self._next = handler
        return handler

    def handle(self, request: dict) -> Optional[dict]:
        if self._next:
            return self._next.handle(request)
        return None  # end of chain — not handled

    @property
    def name(self) -> str:
        return self.__class__.__name__


# ─── Expense Approval Chain ───────────────────────────────────────────────────

@dataclass
class ExpenseRequest:
    amount: float
    description: str
    requester: str


class TeamLeadApprover(Handler):
    LIMIT = 500.0

    def handle(self, request: dict) -> Optional[dict]:
        expense = request["expense"]
        if expense.amount <= self.LIMIT:
            return {
                "approved": True,
                "approver": "Team Lead",
                "message": f"Approved ${expense.amount:.2f} by Team Lead",
            }
        print(f"  [TeamLead] ${expense.amount:.2f} exceeds limit (${self.LIMIT}), escalating...")
        return super().handle(request)


class ManagerApprover(Handler):
    LIMIT = 5000.0

    def handle(self, request: dict) -> Optional[dict]:
        expense = request["expense"]
        if expense.amount <= self.LIMIT:
            return {
                "approved": True,
                "approver": "Manager",
                "message": f"Approved ${expense.amount:.2f} by Manager",
            }
        print(f"  [Manager] ${expense.amount:.2f} exceeds limit (${self.LIMIT}), escalating...")
        return super().handle(request)


class DirectorApprover(Handler):
    LIMIT = 50000.0

    def handle(self, request: dict) -> Optional[dict]:
        expense = request["expense"]
        if expense.amount <= self.LIMIT:
            return {
                "approved": True,
                "approver": "Director",
                "message": f"Approved ${expense.amount:.2f} by Director",
            }
        print(f"  [Director] ${expense.amount:.2f} exceeds limit (${self.LIMIT}), escalating...")
        return super().handle(request)


class CFOApprover(Handler):
    def handle(self, request: dict) -> Optional[dict]:
        expense = request["expense"]
        return {
            "approved": True,
            "approver": "CFO",
            "message": f"Approved ${expense.amount:.2f} by CFO",
        }


# ─── Middleware Chain (HTTP) ───────────────────────────────────────────────────

class Middleware(ABC):
    def __init__(self):
        self._next: Optional["Middleware"] = None

    def set_next(self, middleware: "Middleware") -> "Middleware":
        self._next = middleware
        return middleware

    def pass_to_next(self, request: dict) -> dict:
        if self._next:
            return self._next.process(request)
        return {"status": 200, "body": "OK"}

    @abstractmethod
    def process(self, request: dict) -> dict: ...


class RateLimiter(Middleware):
    def __init__(self, max_requests: int = 5):
        super().__init__()
        self._count: dict[str, int] = {}
        self._max = max_requests

    def process(self, request: dict) -> dict:
        ip = request.get("ip", "unknown")
        self._count[ip] = self._count.get(ip, 0) + 1
        if self._count[ip] > self._max:
            print(f"  [RateLimit] IP {ip} blocked (too many requests)")
            return {"status": 429, "body": "Too Many Requests"}
        print(f"  [RateLimit] IP {ip}: {self._count[ip]}/{self._max}")
        return self.pass_to_next(request)


class AuthMiddleware(Middleware):
    def __init__(self, valid_tokens: set[str]):
        super().__init__()
        self._tokens = valid_tokens

    def process(self, request: dict) -> dict:
        token = request.get("headers", {}).get("Authorization", "")
        if token not in self._tokens:
            print(f"  [Auth] Invalid token: {token!r}")
            return {"status": 401, "body": "Unauthorized"}
        print(f"  [Auth] Token valid")
        return self.pass_to_next(request)


class LoggingMiddleware(Middleware):
    def process(self, request: dict) -> dict:
        print(f"  [Log] {request.get('method', 'GET')} {request.get('path', '/')}")
        response = self.pass_to_next(request)
        print(f"  [Log] Response: {response['status']}")
        return response


class CachingMiddleware(Middleware):
    def __init__(self):
        super().__init__()
        self._cache: dict[str, dict] = {}

    def process(self, request: dict) -> dict:
        if request.get("method", "GET") == "GET":
            cache_key = request.get("path", "/")
            if cache_key in self._cache:
                print(f"  [Cache] HIT for {cache_key}")
                return self._cache[cache_key]
            response = self.pass_to_next(request)
            self._cache[cache_key] = response
            return response
        return self.pass_to_next(request)


# ─── Support Ticket Priority Chain ────────────────────────────────────────────

class SupportLevel(Enum):
    L1 = auto()
    L2 = auto()
    L3 = auto()


class SupportHandler(ABC):
    def __init__(self, level: SupportLevel):
        self._level = level
        self._next: Optional["SupportHandler"] = None

    def set_next(self, handler: "SupportHandler") -> "SupportHandler":
        self._next = handler
        return handler

    @abstractmethod
    def handle_ticket(self, ticket: dict) -> None: ...

    def escalate(self, ticket: dict) -> None:
        if self._next:
            print(f"  Escalating to {self._next._level.name}...")
            self._next.handle_ticket(ticket)
        else:
            print(f"  Ticket unresolved — creating engineering task")


class L1Support(SupportHandler):
    def __init__(self):
        super().__init__(SupportLevel.L1)

    def handle_ticket(self, ticket: dict) -> None:
        if ticket.get("priority") == "low":
            print(f"  [L1] Resolved: {ticket['issue']} (FAQ response)")
        else:
            self.escalate(ticket)


class L2Support(SupportHandler):
    def __init__(self):
        super().__init__(SupportLevel.L2)

    def handle_ticket(self, ticket: dict) -> None:
        if ticket.get("priority") in ("low", "medium"):
            print(f"  [L2] Resolved: {ticket['issue']} (technical support)")
        else:
            self.escalate(ticket)


class L3Support(SupportHandler):
    def __init__(self):
        super().__init__(SupportLevel.L3)

    def handle_ticket(self, ticket: dict) -> None:
        print(f"  [L3] Engineering fix deployed for: {ticket['issue']}")


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Chain: Expense Approval ===")
    chain = TeamLeadApprover()
    chain.set_next(ManagerApprover()).set_next(DirectorApprover()).set_next(CFOApprover())

    for amount in [200, 3000, 25000, 80000]:
        expense = ExpenseRequest(amount, "Business expense", "Alice")
        result = chain.handle({"expense": expense})
        print(f"  → {result['message']}\n")

    print("=== Chain: HTTP Middleware ===")
    rate_limiter = RateLimiter(max_requests=2)
    rate_limiter.set_next(AuthMiddleware({"Bearer token123"})).set_next(CachingMiddleware()).set_next(LoggingMiddleware())

    requests = [
        {"method": "GET", "path": "/api/users", "ip": "1.2.3.4", "headers": {"Authorization": "Bearer token123"}},
        {"method": "GET", "path": "/api/users", "ip": "1.2.3.4", "headers": {"Authorization": "Bearer token123"}},
        {"method": "GET", "path": "/api/users", "ip": "1.2.3.4", "headers": {"Authorization": "Bearer token123"}},  # rate limited
    ]
    for req in requests:
        print(f"\nRequest: {req['path']}")
        resp = rate_limiter.process(req)
        print(f"Final response: {resp}")

    print("\n=== Chain: Support Tickets ===")
    l1 = L1Support()
    l1.set_next(L2Support()).set_next(L3Support())

    tickets = [
        {"issue": "How to reset password?", "priority": "low"},
        {"issue": "Can't connect to API", "priority": "medium"},
        {"issue": "Data corruption in production", "priority": "critical"},
    ]
    for ticket in tickets:
        print(f"\nTicket: {ticket['issue']} [{ticket['priority']}]")
        l1.handle_ticket(ticket)
