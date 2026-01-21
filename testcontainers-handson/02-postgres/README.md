# Step 02: PostgreSQL with SQLAlchemy

## Goal
Test SQLAlchemy models and repositories with real PostgreSQL.

## Run

```bash
python -m pytest test_sqlalchemy.py -v
```

## Key Patterns

### 1. Session-scoped Container
Start container once per test session for speed:

```python
@pytest.fixture(scope="session")
def postgres():
    with PostgresContainer("postgres:16-alpine") as container:
        yield container
```

### 2. Per-test Transaction Rollback
Each test runs in a transaction that gets rolled back:

```python
@pytest.fixture
def session(postgres, engine):
    with Session(engine) as session:
        yield session
        session.rollback()  # Clean up
```

### 3. Testing Repositories
Test actual database operations:

```python
def test_create_user(session):
    repo = UserRepository(session)
    user = repo.create(User(name="Alice"))
    assert user.id is not None
```

## Files

- `models.py` - SQLAlchemy models
- `repository.py` - Repository implementation
- `conftest.py` - Shared fixtures
- `test_sqlalchemy.py` - Tests with SQLAlchemy
- `test_repository.py` - Repository tests
