# Python Protocol Hands-on Tutorial

Learn Python Protocol - structural subtyping for flexible interfaces.

## Prerequisites

- Python 3.11+

## What You'll Learn

1. **01-basics**: Protocol vs ABC, basic usage
2. **02-structural-typing**: Duck typing with type safety
3. **03-dependency-injection**: Using Protocol for DI
4. **04-testing**: Easy mocking with Protocol

## Quick Start

```bash
pip install -r requirements.txt
cd 01-basics
python example.py
python -m pytest test_protocol.py -v
```

## Why Protocol?

```python
from typing import Protocol

# Define what you need, not how it's implemented
class Repository(Protocol):
    def save(self, item: dict) -> None: ...
    def find(self, id: int) -> dict | None: ...

# Any class with these methods works!
# No inheritance required (structural typing)
```
