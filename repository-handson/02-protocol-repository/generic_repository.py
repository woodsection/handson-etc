"""
Generic Repository Protocol

Demonstrates:
- Generic type parameters
- Base repository interface
- Type-safe repository pattern
"""

from typing import Protocol, TypeVar, Generic, Optional, List
from dataclasses import dataclass, field
from datetime import datetime


# ============================================================
# Type Variables
# ============================================================

T = TypeVar("T")  # Entity type
ID = TypeVar("ID")  # ID type (int, str, UUID, etc.)


# ============================================================
# Generic Repository Protocol
# ============================================================

class Repository(Protocol[T, ID]):
    """
    Generic repository interface.
    
    Defines standard CRUD operations that any repository should have.
    Type parameters:
        T: The entity type
        ID: The ID type
    """
    
    def save(self, entity: T) -> T:
        """Save an entity, returns the saved entity with ID"""
        ...
    
    def find_by_id(self, id: ID) -> Optional[T]:
        """Find entity by ID, returns None if not found"""
        ...
    
    def find_all(self) -> List[T]:
        """Find all entities"""
        ...
    
    def delete(self, id: ID) -> bool:
        """Delete entity by ID, returns True if deleted"""
        ...
    
    def exists(self, id: ID) -> bool:
        """Check if entity exists"""
        ...
    
    def count(self) -> int:
        """Count all entities"""
        ...


# ============================================================
# Domain Entities
# ============================================================

@dataclass
class User:
    id: Optional[int] = None
    email: str = ""
    name: str = ""
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class Product:
    id: Optional[str] = None  # String ID (SKU)
    name: str = ""
    price: float = 0.0
    stock: int = 0


# ============================================================
# In-Memory Implementations
# ============================================================

class InMemoryRepository(Generic[T, ID]):
    """
    Generic in-memory repository implementation.
    
    Base class that provides common functionality.
    """
    
    def __init__(self):
        self._store: dict[ID, T] = {}
    
    def find_by_id(self, id: ID) -> Optional[T]:
        return self._store.get(id)
    
    def find_all(self) -> List[T]:
        return list(self._store.values())
    
    def delete(self, id: ID) -> bool:
        if id in self._store:
            del self._store[id]
            return True
        return False
    
    def exists(self, id: ID) -> bool:
        return id in self._store
    
    def count(self) -> int:
        return len(self._store)
    
    # Subclasses must implement save() to handle ID generation


class InMemoryUserRepository(InMemoryRepository[User, int]):
    """
    User repository with auto-incrementing int IDs.
    """
    
    def __init__(self):
        super().__init__()
        self._next_id = 1
    
    def save(self, entity: User) -> User:
        if entity.id is None:
            entity.id = self._next_id
            self._next_id += 1
        self._store[entity.id] = entity
        return entity


class InMemoryProductRepository(InMemoryRepository[Product, str]):
    """
    Product repository with string IDs (SKU).
    """
    
    def save(self, entity: Product) -> Product:
        if entity.id is None:
            raise ValueError("Product must have an ID (SKU)")
        self._store[entity.id] = entity
        return entity


# ============================================================
# Type-Safe Usage
# ============================================================

def process_repository(repo: Repository[User, int]) -> None:
    """Function that accepts any User repository"""
    users = repo.find_all()
    print(f"Found {repo.count()} users")
    for user in users:
        print(f"  - {user.name} ({user.email})")


def main():
    print("=" * 50)
    print("Generic Repository Pattern")
    print("=" * 50)
    
    # User repository (int IDs)
    print("\n1. User Repository (int IDs):")
    user_repo = InMemoryUserRepository()
    
    user1 = user_repo.save(User(email="alice@example.com", name="Alice"))
    user2 = user_repo.save(User(email="bob@example.com", name="Bob"))
    
    print(f"   Saved user with ID: {user1.id}")
    print(f"   Saved user with ID: {user2.id}")
    print(f"   Total users: {user_repo.count()}")
    
    found = user_repo.find_by_id(1)
    print(f"   Found by ID 1: {found.name if found else 'Not found'}")
    
    # Product repository (string IDs)
    print("\n2. Product Repository (string IDs):")
    product_repo = InMemoryProductRepository()
    
    product1 = product_repo.save(Product(id="SKU-001", name="Widget", price=9.99, stock=100))
    product2 = product_repo.save(Product(id="SKU-002", name="Gadget", price=19.99, stock=50))
    
    print(f"   Saved product: {product1.id} - {product1.name}")
    print(f"   Saved product: {product2.id} - {product2.name}")
    
    found = product_repo.find_by_id("SKU-001")
    print(f"   Found by SKU-001: {found.name if found else 'Not found'}")
    
    # Using the generic function
    print("\n3. Generic function accepting Repository[User, int]:")
    process_repository(user_repo)


if __name__ == "__main__":
    main()
