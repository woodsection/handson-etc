# Testcontainers Hands-on Tutorial

Learn Testcontainers - Docker containers for integration tests.

## Prerequisites

- Docker running
- Python 3.11+

## What You'll Learn

1. **01-basics**: Start containers in tests
2. **02-postgres**: PostgreSQL integration tests
3. **03-redis**: Redis integration tests
4. **04-integration-tests**: Full application testing

## Quick Start

```bash
pip install -r requirements.txt
cd 01-basics
python -m pytest test_basics.py -v
```

## Why Testcontainers?

- **Real dependencies**: Test against real PostgreSQL, not mocks
- **Isolation**: Each test gets fresh containers
- **Reproducible**: Same environment everywhere
- **Fast**: Containers start in seconds
