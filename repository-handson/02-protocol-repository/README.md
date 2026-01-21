# Step 02: Repository as Protocol

## Goal
Define repositories using Python Protocol for maximum flexibility.

## Run

```bash
python generic_repository.py
python specialized_repositories.py
```

## Key Concepts

### Generic Repository Protocol

```python
from typing import Protocol, TypeVar, Generic, Optional, List

T = TypeVar("T")
ID = TypeVar("ID")

class Repository(Protocol[T, ID]):
    """Generic repository interface"""
    def save(self, entity: T) -> T: ...
    def find_by_id(self, id: ID) -> Optional[T]: ...
    def find_all(self) -> List[T]: ...
    def delete(self, id: ID) -> bool: ...
```

### Domain-Specific Methods

```python
class UserRepository(Repository[User, int], Protocol):
    """User-specific repository methods"""
    def find_by_email(self, email: str) -> Optional[User]: ...
    def find_active_users(self) -> List[User]: ...
```

## Files

- `generic_repository.py` - Generic repository Protocol
- `specialized_repositories.py` - Domain-specific repositories
