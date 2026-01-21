# Step 04: Async Repository with SQLAlchemy

## Goal
Implement async repositories using SQLAlchemy 2.0 and AsyncSession.

## Prerequisites

```bash
pip install sqlalchemy[asyncio] asyncpg pytest-asyncio
```

## Run

```bash
python example.py
python -m pytest test_async_repository.py -v
```

## Key Concepts

### Async Repository Protocol

```python
from typing import Protocol, Optional, List

class AsyncUserRepository(Protocol):
    async def save(self, user: User) -> User: ...
    async def find_by_id(self, user_id: int) -> Optional[User]: ...
    async def find_all(self) -> List[User]: ...
```

### SQLAlchemy AsyncSession

```python
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

engine = create_async_engine("postgresql+asyncpg://...")
async_session = async_sessionmaker(engine)

async with async_session() as session:
    result = await session.execute(select(User))
    users = result.scalars().all()
```

### Testing with pytest-asyncio

```python
import pytest

@pytest.mark.asyncio
async def test_create_user(session):
    repo = SQLAlchemyUserRepository(session)
    user = await repo.save(User(name="Alice"))
    assert user.id is not None
```

## Files

- `models.py` - SQLAlchemy async models
- `async_repository.py` - Async repository implementation
- `example.py` - Usage example
- `test_async_repository.py` - Async tests
