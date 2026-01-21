# Step 04: Testing Migrations with Testcontainers

## Goal
Test Alembic migrations against a real PostgreSQL database using Testcontainers.

## Why Test Migrations?

- Catch errors before production
- Verify data migrations work correctly
- Test upgrade AND downgrade paths
- Ensure migrations work on target database (not just SQLite)

## Run Tests

```bash
# Requires Docker running
python -m pytest test_migrations.py -v
```

## Test Strategy

1. Start PostgreSQL container
2. Run migrations (upgrade head)
3. Verify schema is correct
4. Test downgrade
5. Clean up

## Files

- `test_migrations.py` - Migration tests
- `conftest.py` - Pytest fixtures
