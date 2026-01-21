# Step 01: Testcontainers Basics

## Goal
Start containers in tests and verify they're running.

## Run

```bash
python -m pytest test_basics.py -v
```

## Key Pattern

```python
from testcontainers.postgres import PostgresContainer

def test_with_postgres():
    with PostgresContainer("postgres:16") as postgres:
        # Container starts here
        url = postgres.get_connection_url()
        # Use the database
        # Container stops when exiting the context
```
