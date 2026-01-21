# Repository Pattern Hands-on Tutorial

Learn the Repository Pattern - abstract data access behind a clean interface.

## Prerequisites

- Python 3.11+

## What You'll Learn

1. **01-basics**: What is Repository Pattern
2. **02-protocol-repository**: Repository as Protocol
3. **03-testing**: Test with fake repositories
4. **04-async-repository**: Async repositories with SQLAlchemy

## Quick Start

```bash
pip install -r requirements.txt
cd 01-basics
python example.py
python -m pytest test_repository.py -v
```

## Why Repository Pattern?

```python
# Without Repository - business logic coupled to database
class UserService:
    def create_user(self, name):
        conn = sqlite3.connect("db.sqlite")
        conn.execute("INSERT INTO users...")  # SQL in service!

# With Repository - clean separation
class UserService:
    def __init__(self, repo: UserRepository):
        self._repo = repo
    
    def create_user(self, name):
        user = User(name=name)
        return self._repo.save(user)  # No SQL here!
```

Benefits:
- Test business logic without database
- Swap storage (SQLite -> PostgreSQL) without changing service
- Single Responsibility Principle
