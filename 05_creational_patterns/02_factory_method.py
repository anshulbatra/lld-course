"""
Factory Method Pattern
Define an interface for creating objects, but let subclasses decide which class.

Key idea: instead of "new ConcreteProduct()", call a factory method that
returns the right product. The caller doesn't know the concrete class.
"""

from abc import ABC, abstractmethod
from enum import Enum, auto


# ─── Basic Factory Method ─────────────────────────────────────────────────────

class Notification(ABC):
    @abstractmethod
    def send(self, recipient: str, message: str) -> None: ...

    @abstractmethod
    def get_channel(self) -> str: ...


class EmailNotification(Notification):
    def send(self, recipient: str, message: str) -> None:
        print(f"[EMAIL → {recipient}] {message}")

    def get_channel(self) -> str:
        return "email"


class SMSNotification(Notification):
    def send(self, recipient: str, message: str) -> None:
        print(f"[SMS → {recipient}] {message[:160]}")

    def get_channel(self) -> str:
        return "sms"


class PushNotification(Notification):
    def send(self, recipient: str, message: str) -> None:
        print(f"[PUSH → {recipient} device] {message}")

    def get_channel(self) -> str:
        return "push"


# Factory Method — subclasses override create_notification()
class NotificationService(ABC):
    @abstractmethod
    def create_notification(self) -> Notification:
        """Factory Method — subclasses decide which Notification to make."""
        ...

    def notify(self, recipient: str, message: str) -> None:
        """Template method that uses the factory method."""
        notification = self.create_notification()
        print(f"Sending via {notification.get_channel()}...")
        notification.send(recipient, message)


class EmailNotificationService(NotificationService):
    def create_notification(self) -> Notification:
        return EmailNotification()


class SMSNotificationService(NotificationService):
    def create_notification(self) -> Notification:
        return SMSNotification()


class PushNotificationService(NotificationService):
    def create_notification(self) -> Notification:
        return PushNotification()


# ─── Simple Factory (not a GoF pattern, but extremely common) ─────────────────
# A static factory method — no subclassing needed.

class NotificationType(Enum):
    EMAIL = auto()
    SMS = auto()
    PUSH = auto()


class NotificationFactory:
    """Simple factory — create products based on a parameter."""

    @staticmethod
    def create(notification_type: NotificationType) -> Notification:
        if notification_type == NotificationType.EMAIL:
            return EmailNotification()
        elif notification_type == NotificationType.SMS:
            return SMSNotification()
        elif notification_type == NotificationType.PUSH:
            return PushNotification()
        else:
            raise ValueError(f"Unknown notification type: {notification_type}")


# ─── Registry-based Factory (most extensible) ─────────────────────────────────

class LogHandler(ABC):
    @abstractmethod
    def handle(self, record: dict) -> None: ...


class ConsoleLogHandler(LogHandler):
    def handle(self, record: dict) -> None:
        print(f"CONSOLE [{record['level']}] {record['message']}")


class FileLogHandler(LogHandler):
    def __init__(self, filepath: str):
        self.filepath = filepath

    def handle(self, record: dict) -> None:
        print(f"FILE({self.filepath}) [{record['level']}] {record['message']}")


class DatabaseLogHandler(LogHandler):
    def handle(self, record: dict) -> None:
        print(f"DB INSERT log: {record}")


class LogHandlerRegistry:
    """
    Registry-based factory — new handlers register themselves.
    Adding a new handler = zero changes to existing code (OCP!).
    """
    _handlers: dict[str, type[LogHandler]] = {}

    @classmethod
    def register(cls, name: str, handler_class: type[LogHandler]) -> None:
        cls._handlers[name] = handler_class
        print(f"Registered handler: {name}")

    @classmethod
    def create(cls, name: str, **kwargs) -> LogHandler:
        handler_class = cls._handlers.get(name)
        if not handler_class:
            raise ValueError(f"No handler registered for: {name!r}")
        return handler_class(**kwargs)

    @classmethod
    def available(cls) -> list[str]:
        return list(cls._handlers.keys())


# ─── Real-world: Database Driver Factory ─────────────────────────────────────

class DatabaseDriver(ABC):
    def __init__(self, host: str, port: int, database: str):
        self.host = host
        self.port = port
        self.database = database

    @abstractmethod
    def connect(self) -> None: ...

    @abstractmethod
    def query(self, sql: str) -> list[dict]: ...

    @abstractmethod
    def disconnect(self) -> None: ...

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self.host}:{self.port}/{self.database})"


class PostgresDriver(DatabaseDriver):
    def connect(self) -> None:
        print(f"Connecting to Postgres at {self.host}:{self.port}/{self.database}")

    def query(self, sql: str) -> list[dict]:
        print(f"[Postgres] {sql}")
        return []

    def disconnect(self) -> None:
        print("Postgres connection closed")


class MySQLDriver(DatabaseDriver):
    def connect(self) -> None:
        print(f"Connecting to MySQL at {self.host}:{self.port}/{self.database}")

    def query(self, sql: str) -> list[dict]:
        print(f"[MySQL] {sql}")
        return []

    def disconnect(self) -> None:
        print("MySQL connection closed")


class SQLiteDriver(DatabaseDriver):
    def connect(self) -> None:
        print(f"Connecting to SQLite file: {self.database}")

    def query(self, sql: str) -> list[dict]:
        print(f"[SQLite] {sql}")
        return []

    def disconnect(self) -> None:
        print("SQLite connection closed")


def database_driver_factory(
    dialect: str, host: str, port: int, database: str
) -> DatabaseDriver:
    drivers = {
        "postgres": PostgresDriver,
        "mysql": MySQLDriver,
        "sqlite": SQLiteDriver,
    }
    driver_class = drivers.get(dialect.lower())
    if not driver_class:
        raise ValueError(f"Unsupported dialect: {dialect}")
    return driver_class(host, port, database)


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Factory Method Pattern ===")
    services: list[NotificationService] = [
        EmailNotificationService(),
        SMSNotificationService(),
        PushNotificationService(),
    ]
    for svc in services:
        svc.notify("alice", "Your order is ready!")

    print("\n=== Simple Factory ===")
    for nt in NotificationType:
        n = NotificationFactory.create(nt)
        n.send("bob", "Test message")

    print("\n=== Registry-based Factory ===")
    LogHandlerRegistry.register("console", ConsoleLogHandler)
    LogHandlerRegistry.register("file", FileLogHandler)
    LogHandlerRegistry.register("database", DatabaseLogHandler)

    print(f"Available handlers: {LogHandlerRegistry.available()}")
    h1 = LogHandlerRegistry.create("console")
    h2 = LogHandlerRegistry.create("file", filepath="/var/log/app.log")

    record = {"level": "INFO", "message": "User logged in"}
    h1.handle(record)
    h2.handle(record)

    print("\n=== Database Driver Factory ===")
    driver = database_driver_factory("postgres", "localhost", 5432, "app_db")
    driver.connect()
    driver.query("SELECT * FROM users")
    driver.disconnect()
