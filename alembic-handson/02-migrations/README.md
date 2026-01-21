# Step 02: Creating and Running Migrations

## Goal
Create migrations, understand autogenerate, and manage migration history.

## Migration Commands

### Create a Migration

```bash
# Autogenerate from model changes
alembic revision --autogenerate -m "Add users table"

# Create empty migration (for manual edits)
alembic revision -m "Add custom index"
```

### Run Migrations

```bash
# Upgrade to latest
alembic upgrade head

# Upgrade one version
alembic upgrade +1

# Upgrade to specific version
alembic upgrade ae1027a6acf

# Downgrade one version
alembic downgrade -1

# Downgrade to beginning
alembic downgrade base
```

### Check Status

```bash
# Current version
alembic current

# History
alembic history

# Show specific revision
alembic show ae1027a6acf
```

## Migration File Structure

```python
"""Add users table

Revision ID: ae1027a6acf
Revises: 
Create Date: 2024-01-20 10:30:00.000000
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers
revision = 'ae1027a6acf'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email')
    )

def downgrade():
    op.drop_table('users')
```

## Example Migrations

See the example migration files in this directory.
