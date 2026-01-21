"""
Specialized Repository Protocols

Demonstrates:
- Domain-specific repository methods
- Composing repository interfaces
- Query methods beyond basic CRUD
"""

from typing import Protocol, Optional, List
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


# ============================================================
# Domain Models
# ============================================================

class OrderStatus(Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


@dataclass
class User:
    id: Optional[int] = None
    email: str = ""
    name: str = ""
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class Order:
    id: Optional[int] = None
    user_id: int = 0
    total: float = 0.0
    status: OrderStatus = OrderStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class Product:
    id: Optional[int] = None
    name: str = ""
    price: float = 0.0
    stock: int = 0
    category: str = ""


# ============================================================
# Specialized Repository Protocols
# ============================================================

class UserRepository(Protocol):
    """
    User repository with domain-specific query methods.
    """
    
    # Basic CRUD
    def save(self, user: User) -> User: ...
    def find_by_id(self, user_id: int) -> Optional[User]: ...
    def delete(self, user_id: int) -> bool: ...
    
    # Domain-specific queries
    def find_by_email(self, email: str) -> Optional[User]: ...
    def find_active_users(self) -> List[User]: ...
    def find_by_name_contains(self, name_part: str) -> List[User]: ...
    def count_active(self) -> int: ...


class OrderRepository(Protocol):
    """
    Order repository with business-specific queries.
    """
    
    # Basic CRUD
    def save(self, order: Order) -> Order: ...
    def find_by_id(self, order_id: int) -> Optional[Order]: ...
    
    # Domain-specific queries
    def find_by_user(self, user_id: int) -> List[Order]: ...
    def find_by_status(self, status: OrderStatus) -> List[Order]: ...
    def find_pending_orders(self) -> List[Order]: ...
    def find_recent_orders(self, days: int = 7) -> List[Order]: ...
    def total_revenue(self) -> float: ...
    def total_revenue_by_user(self, user_id: int) -> float: ...


class ProductRepository(Protocol):
    """
    Product repository with inventory-related queries.
    """
    
    # Basic CRUD
    def save(self, product: Product) -> Product: ...
    def find_by_id(self, product_id: int) -> Optional[Product]: ...
    
    # Domain-specific queries
    def find_by_category(self, category: str) -> List[Product]: ...
    def find_in_stock(self) -> List[Product]: ...
    def find_low_stock(self, threshold: int = 10) -> List[Product]: ...
    def find_by_price_range(self, min_price: float, max_price: float) -> List[Product]: ...
    def update_stock(self, product_id: int, quantity: int) -> bool: ...


# ============================================================
# In-Memory Implementations
# ============================================================

class InMemoryUserRepository:
    """Implementation of UserRepository"""
    
    def __init__(self):
        self._users: dict[int, User] = {}
        self._next_id = 1
    
    def save(self, user: User) -> User:
        if user.id is None:
            user.id = self._next_id
            self._next_id += 1
        self._users[user.id] = user
        return user
    
    def find_by_id(self, user_id: int) -> Optional[User]:
        return self._users.get(user_id)
    
    def delete(self, user_id: int) -> bool:
        return self._users.pop(user_id, None) is not None
    
    def find_by_email(self, email: str) -> Optional[User]:
        return next((u for u in self._users.values() if u.email == email), None)
    
    def find_active_users(self) -> List[User]:
        return [u for u in self._users.values() if u.is_active]
    
    def find_by_name_contains(self, name_part: str) -> List[User]:
        return [u for u in self._users.values() if name_part.lower() in u.name.lower()]
    
    def count_active(self) -> int:
        return sum(1 for u in self._users.values() if u.is_active)


class InMemoryOrderRepository:
    """Implementation of OrderRepository"""
    
    def __init__(self):
        self._orders: dict[int, Order] = {}
        self._next_id = 1
    
    def save(self, order: Order) -> Order:
        if order.id is None:
            order.id = self._next_id
            self._next_id += 1
        self._orders[order.id] = order
        return order
    
    def find_by_id(self, order_id: int) -> Optional[Order]:
        return self._orders.get(order_id)
    
    def find_by_user(self, user_id: int) -> List[Order]:
        return [o for o in self._orders.values() if o.user_id == user_id]
    
    def find_by_status(self, status: OrderStatus) -> List[Order]:
        return [o for o in self._orders.values() if o.status == status]
    
    def find_pending_orders(self) -> List[Order]:
        return self.find_by_status(OrderStatus.PENDING)
    
    def find_recent_orders(self, days: int = 7) -> List[Order]:
        from datetime import timedelta
        cutoff = datetime.now() - timedelta(days=days)
        return [o for o in self._orders.values() if o.created_at >= cutoff]
    
    def total_revenue(self) -> float:
        return sum(o.total for o in self._orders.values() 
                   if o.status not in [OrderStatus.CANCELLED, OrderStatus.PENDING])
    
    def total_revenue_by_user(self, user_id: int) -> float:
        return sum(o.total for o in self._orders.values() 
                   if o.user_id == user_id 
                   and o.status not in [OrderStatus.CANCELLED, OrderStatus.PENDING])


class InMemoryProductRepository:
    """Implementation of ProductRepository"""
    
    def __init__(self):
        self._products: dict[int, Product] = {}
        self._next_id = 1
    
    def save(self, product: Product) -> Product:
        if product.id is None:
            product.id = self._next_id
            self._next_id += 1
        self._products[product.id] = product
        return product
    
    def find_by_id(self, product_id: int) -> Optional[Product]:
        return self._products.get(product_id)
    
    def find_by_category(self, category: str) -> List[Product]:
        return [p for p in self._products.values() if p.category == category]
    
    def find_in_stock(self) -> List[Product]:
        return [p for p in self._products.values() if p.stock > 0]
    
    def find_low_stock(self, threshold: int = 10) -> List[Product]:
        return [p for p in self._products.values() if 0 < p.stock <= threshold]
    
    def find_by_price_range(self, min_price: float, max_price: float) -> List[Product]:
        return [p for p in self._products.values() if min_price <= p.price <= max_price]
    
    def update_stock(self, product_id: int, quantity: int) -> bool:
        product = self._products.get(product_id)
        if product:
            product.stock = quantity
            return True
        return False


# ============================================================
# Service Layer Using Repositories
# ============================================================

class EcommerceService:
    """
    Service that uses multiple repositories.
    
    Shows how repositories compose in a real application.
    """
    
    def __init__(
        self,
        user_repo: UserRepository,
        order_repo: OrderRepository,
        product_repo: ProductRepository
    ):
        self.users = user_repo
        self.orders = order_repo
        self.products = product_repo
    
    def place_order(self, user_id: int, product_id: int, quantity: int) -> Order:
        """Place an order for a user"""
        
        user = self.users.find_by_id(user_id)
        if not user or not user.is_active:
            raise ValueError("Invalid or inactive user")
        
        product = self.products.find_by_id(product_id)
        if not product:
            raise ValueError("Product not found")
        
        if product.stock < quantity:
            raise ValueError(f"Insufficient stock: {product.stock} available")
        
        # Create order
        total = product.price * quantity
        order = Order(user_id=user_id, total=total, status=OrderStatus.PENDING)
        saved_order = self.orders.save(order)
        
        # Update stock
        self.products.update_stock(product_id, product.stock - quantity)
        
        return saved_order
    
    def get_user_summary(self, user_id: int) -> dict:
        """Get summary of user's activity"""
        
        user = self.users.find_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        orders = self.orders.find_by_user(user_id)
        revenue = self.orders.total_revenue_by_user(user_id)
        
        return {
            "user": user.name,
            "total_orders": len(orders),
            "total_spent": revenue,
            "pending_orders": len([o for o in orders if o.status == OrderStatus.PENDING])
        }


# ============================================================
# Demo
# ============================================================

def main():
    print("=" * 60)
    print("Specialized Repository Pattern")
    print("=" * 60)
    
    # Create repositories
    user_repo = InMemoryUserRepository()
    order_repo = InMemoryOrderRepository()
    product_repo = InMemoryProductRepository()
    
    # Create service
    service = EcommerceService(user_repo, order_repo, product_repo)
    
    # Setup data
    print("\n1. Creating users, products, and orders...")
    
    alice = user_repo.save(User(email="alice@example.com", name="Alice"))
    bob = user_repo.save(User(email="bob@example.com", name="Bob"))
    inactive = user_repo.save(User(email="inactive@example.com", name="Inactive", is_active=False))
    
    widget = product_repo.save(Product(name="Widget", price=9.99, stock=100, category="Electronics"))
    gadget = product_repo.save(Product(name="Gadget", price=29.99, stock=5, category="Electronics"))
    book = product_repo.save(Product(name="Python Book", price=49.99, stock=20, category="Books"))
    
    # Place some orders
    order1 = service.place_order(alice.id, widget.id, 2)
    order1.status = OrderStatus.CONFIRMED
    
    order2 = service.place_order(alice.id, gadget.id, 1)
    
    order3 = service.place_order(bob.id, book.id, 1)
    order3.status = OrderStatus.SHIPPED
    
    print(f"   Created {user_repo.count_active()} active users")
    print(f"   Created {len(product_repo.find_in_stock())} in-stock products")
    print(f"   Placed 3 orders")
    
    # Demo specialized queries
    print("\n2. Domain-specific queries:")
    
    print(f"\n   Active users: {[u.name for u in user_repo.find_active_users()]}")
    print(f"   Pending orders: {len(order_repo.find_pending_orders())}")
    print(f"   Low stock products: {[p.name for p in product_repo.find_low_stock(threshold=10)]}")
    print(f"   Electronics: {[p.name for p in product_repo.find_by_category('Electronics')]}")
    print(f"   Total revenue: ${order_repo.total_revenue():.2f}")
    
    # Demo service
    print("\n3. User summary:")
    summary = service.get_user_summary(alice.id)
    print(f"   Alice: {summary}")


if __name__ == "__main__":
    main()
