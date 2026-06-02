"""
Single Responsibility Principle (SRP)
"A class should have only one reason to change."

One class = one concern = one actor who could request changes.
"""


# ─── VIOLATION ────────────────────────────────────────────────────────────────

class BadUserService:
    """God class — 4 reasons to change (DB, email, PDF, validation)."""

    def __init__(self, db_url: str):
        self._db_url = db_url

    def create_user(self, name: str, email: str) -> dict:
        # DB logic mixed in
        print(f"[DB] INSERT INTO users VALUES ('{name}', '{email}')")
        user = {"id": 1, "name": name, "email": email}

        # Email logic mixed in
        print(f"[Email] Sending welcome email to {email}")

        # Validation mixed in
        if "@" not in email:
            raise ValueError("Invalid email")

        # Reporting mixed in
        print(f"[Report] Generating onboarding PDF for {name}")

        return user


# ─── CORRECT: Each class has one reason to change ────────────────────────────

class UserValidator:
    """Reason to change: validation rules change."""

    def validate(self, name: str, email: str) -> None:
        if not name or len(name) < 2:
            raise ValueError("Name must be at least 2 characters")
        if "@" not in email or "." not in email.split("@")[-1]:
            raise ValueError(f"Invalid email: {email}")


class UserRepository:
    """Reason to change: storage technology changes (SQL → NoSQL, etc.)."""

    def __init__(self, db_url: str):
        self._db_url = db_url
        self._store: dict[int, dict] = {}
        self._next_id = 1

    def save(self, name: str, email: str) -> dict:
        user = {"id": self._next_id, "name": name, "email": email}
        self._store[self._next_id] = user
        self._next_id += 1
        print(f"[DB] Saved user: {user}")
        return user

    def find_by_id(self, user_id: int) -> dict | None:
        return self._store.get(user_id)

    def find_by_email(self, email: str) -> dict | None:
        return next((u for u in self._store.values() if u["email"] == email), None)


class EmailService:
    """Reason to change: email provider or templates change."""

    def send_welcome(self, user: dict) -> None:
        print(f"[Email] Welcome email sent to {user['email']}")

    def send_password_reset(self, email: str, token: str) -> None:
        print(f"[Email] Password reset link sent to {email} (token: {token[:8]}...)")


class UserReportService:
    """Reason to change: report format or content requirements change."""

    def generate_onboarding_pdf(self, user: dict) -> str:
        content = f"Welcome PDF for user #{user['id']}: {user['name']}"
        print(f"[Report] {content}")
        return content


class UserService:
    """
    Orchestrator — coordinates the specialists.
    Its only reason to change: the workflow between specialists changes.
    """

    def __init__(
        self,
        repository: UserRepository,
        email_service: EmailService,
        validator: UserValidator,
        report_service: UserReportService,
    ):
        self._repo = repository
        self._email = email_service
        self._validator = validator
        self._reports = report_service

    def register_user(self, name: str, email: str) -> dict:
        self._validator.validate(name, email)
        user = self._repo.save(name, email)
        self._email.send_welcome(user)
        self._reports.generate_onboarding_pdf(user)
        return user

    def reset_password(self, email: str) -> None:
        user = self._repo.find_by_email(email)
        if not user:
            raise ValueError(f"No user found with email: {email}")
        token = "abc123xyz"  # in real code: generate securely
        self._email.send_password_reset(email, token)


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== SRP Violation ===")
    bad_service = BadUserService("mysql://localhost/app")
    try:
        bad_service.create_user("Alice", "alice@example.com")
    except Exception as e:
        print(f"Error: {e}")

    print("\n=== SRP Correct ===")
    repo = UserRepository("mysql://localhost/app")
    email_svc = EmailService()
    validator = UserValidator()
    report_svc = UserReportService()
    service = UserService(repo, email_svc, validator, report_svc)

    user = service.register_user("Alice", "alice@example.com")
    print(f"Registered: {user}")

    service.reset_password("alice@example.com")

    print("\n=== Validation error ===")
    try:
        service.register_user("B", "not-an-email")
    except ValueError as e:
        print(f"Caught: {e}")
