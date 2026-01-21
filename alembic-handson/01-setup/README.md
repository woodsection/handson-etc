# Step 01: Alembic Setup

## Goal
Initialize Alembic in a Python project with SQLAlchemy.

## Project Structure

```
01-setup/
├── models.py        # SQLAlchemy models
├── database.py      # Database configuration
├── alembic.ini      # Alembic configuration
└── alembic/
    ├── env.py       # Migration environment
    └── versions/    # Migration files
```

## Setup Steps

### 1. Install Dependencies

```bash
pip install -r ../requirements.txt
```

### 2. Initialize Alembic

```bash
alembic init alembic
```

This creates:
- `alembic.ini` - Main configuration
- `alembic/env.py` - Migration environment script
- `alembic/versions/` - Where migrations live

### 3. Configure Database URL

Edit `alembic.ini`:
```ini
sqlalchemy.url = postgresql://user:pass@localhost/dbname
```

Or better, use environment variable in `env.py`:
```python
config.set_main_option(
    "sqlalchemy.url",
    os.environ.get("DATABASE_URL", "sqlite:///./app.db")
)
```

### 4. Configure Models in env.py

Edit `alembic/env.py` to import your models:
```python
from models import Base
target_metadata = Base.metadata
```

## Run

```bash
# Create first migration
alembic revision --autogenerate -m "Initial tables"

# Apply migration
alembic upgrade head

# Check current version
alembic current
```

## Files

- `models.py` - Example SQLAlchemy models
- `database.py` - Database configuration
- `alembic.ini.example` - Example configuration
