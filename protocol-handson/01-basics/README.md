# Step 01: Protocol Basics

## Protocol vs ABC

```python
from abc import ABC, abstractmethod
from typing import Protocol

# ABC: Requires explicit inheritance
class RepositoryABC(ABC):
    @abstractmethod
    def save(self, item): ...

class SQLRepo(RepositoryABC):  # Must inherit
    def save(self, item): ...

# Protocol: Structural typing (duck typing with type hints)
class RepositoryProtocol(Protocol):
    def save(self, item): ...

class SQLRepo:  # No inheritance needed!
    def save(self, item): ...

# Type checker accepts SQLRepo as RepositoryProtocol
# because it has the required method
```

## Run Examples

```bash
python example.py
python -m mypy example.py  # Type check
```
