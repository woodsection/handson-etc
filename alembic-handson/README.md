# Alembic Hands-on Tutorial

Learn Alembic - SQLAlchemy database migrations.

## Prerequisites

- Docker (for PostgreSQL via Testcontainers)
- Python 3.11+

## What You'll Learn

1. **01-setup**: Initialize Alembic in a project
2. **02-migrations**: Create and run migrations
3. **03-advanced**: Data migrations, downgrade
4. **04-testcontainers**: Testing migrations with Testcontainers

## Quick Start

```bash
pip install -r requirements.txt
cd 01-setup
alembic init alembic  # Initialize alembic
```

## Key Commands

```bash
# Create migration
alembic revision --autogenerate -m "Add users table"

# Run migrations
alembic upgrade head

# Downgrade
alembic downgrade -1

# Show current version
alembic current
```
