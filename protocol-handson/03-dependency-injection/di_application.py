"""
Full Application Example with Dependency Injection

Demonstrates a realistic application structure with:
- Clean architecture layers
- Protocol-based interfaces
- Proper dependency injection
"""

from typing import Protocol, Optional, List
from dataclasses import dataclass, field
from datetime import datetime
from abc import ABC


# ============================================================
# Domain Layer - Core business logic
# ============================================================

@dataclass
class User:
    """Domain entity"""
    id: Optional[int] = None
    email: str = ""
    name: str = ""
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class Order:
    """Domain entity"""
    id: Optional[int] = None
    user_id: int = 0
    items: List[str] = field(default_factory=list)
    total: float = 0.0
    status: str = "pending"
    created_at: datetime = field(default_factory=datetime.now)


# ============================================================
# Ports - Interfaces defined as Protocols
# ============================================================

class UserRepository(Protocol):
    """Port for user persistence"""
    def find_by_id(self, user_id: int) -> Optional[User]: ...
    def find_by_email(self, email: str) -> Optional[User]: ...
    def save(self, user: User) -> User: ...
    def delete(self, user_id: int) -> bool: ...


class OrderRepository(Protocol):
    """Port for order persistence"""
    def find_by_id(self, order_id: int) -> Optional[Order]: ...
    def find_by_user(self, user_id: int) -> List[Order]: ...
    def save(self, order: Order) -> Order: ...


class EmailSender(Protocol):
    """Port for sending emails"""
    def send(self, to: str, subject: str, body: str) -> bool: ...


class EventPublisher(Protocol):
    """Port for publishing events"""
    def publish(self, event_type: str, data: dict) -> None: ...


# ============================================================
# Application Layer - Use Cases
# ============================================================

class UserRegistrationService:
    """
    Use case: Register a new user
    
    Dependencies are injected, making this easy to test.
    """
    
    def __init__(
        self,
        user_repo: UserRepository,
        email_sender: EmailSender,
        event_publisher: EventPublisher
    ):
        self.user_repo = user_repo
        self.email_sender = email_sender
        self.event_publisher = event_publisher
    
    def register(self, email: str, name: str) -> User:
        """Register a new user"""
        
        # Check if user exists
        existing = self.user_repo.find_by_email(email)
        if existing:
            raise ValueError(f"User with email {email} already exists")
        
        # Create user
        user = User(email=email, name=name)
        saved_user = self.user_repo.save(user)
        
        # Send welcome email
        self.email_sender.send(
            to=email,
            subject="Welcome!",
            body=f"Hello {name}, welcome to our platform!"
        )
        
        # Publish event
        self.event_publisher.publish(
            "user.registered",
            {"user_id": saved_user.id, "email": email}
        )
        
        return saved_user


class OrderService:
    """
    Use case: Manage orders
    """
    
    def __init__(
        self,
        order_repo: OrderRepository,
        user_repo: UserRepository,
        email_sender: EmailSender
    ):
        self.order_repo = order_repo
        self.user_repo = user_repo
        self.email_sender = email_sender
    
    def create_order(self, user_id: int, items: List[str], total: float) -> Order:
        """Create a new order"""
        
        # Verify user exists
        user = self.user_repo.find_by_id(user_id)
        if not user:
            raise ValueError(f"User {user_id} not found")
        
        # Create order
        order = Order(user_id=user_id, items=items, total=total)
        saved_order = self.order_repo.save(order)
        
        # Send confirmation
        self.email_sender.send(
            to=user.email,
            subject="Order Confirmation",
            body=f"Your order #{saved_order.id} has been received."
        )
        
        return saved_order
    
    def get_user_orders(self, user_id: int) -> List[Order]:
        """Get all orders for a user"""
        return self.order_repo.find_by_user(user_id)


# ============================================================
# Adapters - Infrastructure implementations
# ============================================================

class InMemoryUserRepository:
    """Adapter: In-memory user storage"""
    
    def __init__(self):
        self._users: dict[int, User] = {}
        self._email_index: dict[str, int] = {}
        self._next_id = 1
    
    def find_by_id(self, user_id: int) -> Optional[User]:
        return self._users.get(user_id)
    
    def find_by_email(self, email: str) -> Optional[User]:
        user_id = self._email_index.get(email)
        return self._users.get(user_id) if user_id else None
    
    def save(self, user: User) -> User:
        if user.id is None:
            user.id = self._next_id
            self._next_id += 1
        self._users[user.id] = user
        self._email_index[user.email] = user.id
        return user
    
    def delete(self, user_id: int) -> bool:
        user = self._users.pop(user_id, None)
        if user:
            self._email_index.pop(user.email, None)
            return True
        return False


class InMemoryOrderRepository:
    """Adapter: In-memory order storage"""
    
    def __init__(self):
        self._orders: dict[int, Order] = {}
        self._next_id = 1
    
    def find_by_id(self, order_id: int) -> Optional[Order]:
        return self._orders.get(order_id)
    
    def find_by_user(self, user_id: int) -> List[Order]:
        return [o for o in self._orders.values() if o.user_id == user_id]
    
    def save(self, order: Order) -> Order:
        if order.id is None:
            order.id = self._next_id
            self._next_id += 1
        self._orders[order.id] = order
        return order


class ConsoleEmailSender:
    """Adapter: Prints emails to console (for demo/testing)"""
    
    def send(self, to: str, subject: str, body: str) -> bool:
        print(f"\n  📧 Email to: {to}")
        print(f"     Subject: {subject}")
        print(f"     Body: {body}")
        return True


class LoggingEventPublisher:
    """Adapter: Logs events to console"""
    
    def publish(self, event_type: str, data: dict) -> None:
        print(f"\n  📢 Event: {event_type}")
        print(f"     Data: {data}")


# ============================================================
# Composition Root - Wire everything together
# ============================================================

class Application:
    """
    Composition root that wires all dependencies.
    This is the only place that knows about concrete implementations.
    """
    
    def __init__(self):
        # Create adapters
        self._user_repo = InMemoryUserRepository()
        self._order_repo = InMemoryOrderRepository()
        self._email_sender = ConsoleEmailSender()
        self._event_publisher = LoggingEventPublisher()
        
        # Create services with injected dependencies
        self.user_registration = UserRegistrationService(
            user_repo=self._user_repo,
            email_sender=self._email_sender,
            event_publisher=self._event_publisher
        )
        
        self.orders = OrderService(
            order_repo=self._order_repo,
            user_repo=self._user_repo,
            email_sender=self._email_sender
        )


# ============================================================
# Demo
# ============================================================

def main():
    print("=" * 60)
    print("Full Application with Dependency Injection")
    print("=" * 60)
    
    # Create application (wires all dependencies)
    app = Application()
    
    print("\n1. Register a user:")
    user = app.user_registration.register(
        email="alice@example.com",
        name="Alice"
    )
    print(f"\n   Created user: {user}")
    
    print("\n" + "-" * 60)
    print("\n2. Create an order:")
    order = app.orders.create_order(
        user_id=user.id,
        items=["Widget", "Gadget"],
        total=99.99
    )
    print(f"\n   Created order: {order}")
    
    print("\n" + "-" * 60)
    print("\n3. Get user's orders:")
    orders = app.orders.get_user_orders(user.id)
    print(f"   User {user.id} has {len(orders)} order(s)")
    
    print("\n" + "-" * 60)
    print("\n4. Try to register duplicate:")
    try:
        app.user_registration.register("alice@example.com", "Alice 2")
    except ValueError as e:
        print(f"   Expected error: {e}")
    
    print("\n" + "=" * 60)
    print("Key Points:")
    print("  - Services depend on Protocols (interfaces), not implementations")
    print("  - Implementations are injected at construction")
    print("  - Easy to swap implementations (e.g., InMemory -> Postgres)")
    print("  - Easy to test (just provide fake implementations)")


if __name__ == "__main__":
    main()
