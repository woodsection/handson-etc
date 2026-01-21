# Step 04: Full Application Integration Tests

## Goal
Test a complete application with PostgreSQL + Redis using Testcontainers.

## Run

```bash
python -m pytest test_app.py -v
```

## Architecture

```
┌─────────────────────────────────────────────┐
│              Test Suite                      │
├─────────────────────────────────────────────┤
│  ┌─────────┐  ┌─────────┐  ┌─────────────┐ │
│  │ Postgres │  │  Redis  │  │    App      │ │
│  │Container │  │Container│  │  Service    │ │
│  └─────────┘  └─────────┘  └─────────────┘ │
│       │            │              │         │
│       └────────────┴──────────────┘         │
│                    │                        │
│            ┌───────┴───────┐               │
│            │   conftest.py  │               │
│            │   (fixtures)   │               │
│            └───────────────┘               │
└─────────────────────────────────────────────┘
```

## Key Patterns

### Multi-Container Setup
```python
@pytest.fixture(scope="session")
def postgres():
    with PostgresContainer("postgres:16-alpine") as pg:
        yield pg

@pytest.fixture(scope="session")
def redis():
    with RedisContainer("redis:7-alpine") as r:
        yield r
```

### Application Service
```python
@pytest.fixture
def app_service(session, redis_client):
    return UserService(
        repository=UserRepository(session),
        cache=RedisCache(redis_client)
    )
```

## Files

- `app.py` - Application service with database + cache
- `conftest.py` - Multi-container fixtures
- `test_app.py` - Integration tests
