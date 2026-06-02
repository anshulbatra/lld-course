"""
Interface Segregation Principle (ISP)
"Clients should not be forced to depend on interfaces they don't use."

Fat interfaces → forced stub implementations → code smell.
Many small, focused interfaces → clean contracts.
"""

from abc import ABC, abstractmethod


# ─── VIOLATION: Fat interface ─────────────────────────────────────────────────

class BadMultiFunctionDevice(ABC):
    """One fat interface — clients forced to implement all methods."""

    @abstractmethod
    def print_document(self, doc: str) -> None: ...

    @abstractmethod
    def scan_document(self) -> str: ...

    @abstractmethod
    def fax_document(self, doc: str, number: str) -> None: ...

    @abstractmethod
    def copy_document(self) -> None: ...

    @abstractmethod
    def staple(self) -> None: ...


class BadSimplePrinter(BadMultiFunctionDevice):
    """Simple printer can only print — forced to stub everything else."""

    def print_document(self, doc: str) -> None:
        print(f"[Printer] {doc}")

    def scan_document(self) -> str:
        raise NotImplementedError("This printer cannot scan")  # ISP violation!

    def fax_document(self, doc: str, number: str) -> None:
        raise NotImplementedError("This printer cannot fax")

    def copy_document(self) -> None:
        raise NotImplementedError("This printer cannot copy")

    def staple(self) -> None:
        raise NotImplementedError("This printer cannot staple")


# ─── CORRECT: Segregated interfaces ──────────────────────────────────────────

class Printable(ABC):
    @abstractmethod
    def print_document(self, doc: str) -> None: ...


class Scannable(ABC):
    @abstractmethod
    def scan_document(self) -> str: ...


class Faxable(ABC):
    @abstractmethod
    def fax_document(self, doc: str, number: str) -> None: ...


class Copyable(ABC):
    @abstractmethod
    def copy_document(self, doc: str) -> str: ...


class SimplePrinter(Printable):
    """Only implements what it can do."""

    def print_document(self, doc: str) -> None:
        print(f"[SimplePrinter] Printing: {doc}")


class Scanner(Scannable):
    def scan_document(self) -> str:
        print("[Scanner] Scanning document...")
        return "scanned_content"


class AllInOnePrinter(Printable, Scannable, Faxable, Copyable):
    """High-end device that can do everything."""

    def print_document(self, doc: str) -> None:
        print(f"[AllInOne] Printing: {doc}")

    def scan_document(self) -> str:
        print("[AllInOne] Scanning...")
        return "scanned_content"

    def fax_document(self, doc: str, number: str) -> None:
        print(f"[AllInOne] Faxing to {number}: {doc}")

    def copy_document(self, doc: str) -> str:
        print(f"[AllInOne] Copying: {doc}")
        return f"copy_of_{doc}"


# ─── Real-world: User roles and permissions ───────────────────────────────────

class CanRead(ABC):
    @abstractmethod
    def read(self, resource: str) -> str: ...


class CanWrite(ABC):
    @abstractmethod
    def write(self, resource: str, data: str) -> None: ...


class CanDelete(ABC):
    @abstractmethod
    def delete(self, resource: str) -> None: ...


class CanManageUsers(ABC):
    @abstractmethod
    def create_user(self, username: str) -> None: ...

    @abstractmethod
    def delete_user(self, username: str) -> None: ...


class GuestUser(CanRead):
    """Read-only access."""

    def read(self, resource: str) -> str:
        print(f"[Guest] Reading {resource}")
        return f"content_of_{resource}"


class RegularUser(CanRead, CanWrite):
    """Read and write access."""

    def read(self, resource: str) -> str:
        print(f"[User] Reading {resource}")
        return f"content_of_{resource}"

    def write(self, resource: str, data: str) -> None:
        print(f"[User] Writing to {resource}: {data}")


class AdminUser(CanRead, CanWrite, CanDelete, CanManageUsers):
    """Full access."""

    def read(self, resource: str) -> str:
        print(f"[Admin] Reading {resource}")
        return f"content_of_{resource}"

    def write(self, resource: str, data: str) -> None:
        print(f"[Admin] Writing to {resource}: {data}")

    def delete(self, resource: str) -> None:
        print(f"[Admin] Deleting {resource}")

    def create_user(self, username: str) -> None:
        print(f"[Admin] Creating user: {username}")

    def delete_user(self, username: str) -> None:
        print(f"[Admin] Deleting user: {username}")


# Functions that require only what they need
def display_content(reader: CanRead, resource: str) -> None:
    content = reader.read(resource)
    print(f"Displaying: {content}")


def save_draft(writer: CanWrite, resource: str, data: str) -> None:
    writer.write(resource, data)


def purge_resource(deleter: CanDelete, resource: str) -> None:
    deleter.delete(resource)


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== ISP Violation ===")
    bad_printer = BadSimplePrinter()
    bad_printer.print_document("hello.pdf")
    try:
        bad_printer.scan_document()
    except NotImplementedError as e:
        print(f"Forced stub: {e}")

    print("\n=== ISP Correct: Segregated interfaces ===")
    simple = SimplePrinter()
    simple.print_document("hello.pdf")

    all_in_one = AllInOnePrinter()
    all_in_one.print_document("report.pdf")
    scanned = all_in_one.scan_document()
    all_in_one.fax_document("contract.pdf", "+1-555-0100")
    all_in_one.copy_document("memo.pdf")

    print("\n=== ISP Correct: User Permissions ===")
    guest = GuestUser()
    user = RegularUser()
    admin = AdminUser()

    display_content(guest, "public_page")
    save_draft(user, "draft.txt", "my content")
    purge_resource(admin, "old_log.txt")
    admin.create_user("charlie")

    # Type system enforces this:
    # save_draft(guest, ...)  → type error: guest doesn't implement CanWrite
