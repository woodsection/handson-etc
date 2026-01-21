# Step 03: Advanced Migrations

## Goal
Learn data migrations, batch operations, and handling complex scenarios.

## Data Migrations

Sometimes you need to migrate data, not just schema.

```python
def upgrade():
    # 1. Add new column
    op.add_column('users', sa.Column('full_name', sa.String(200)))
    
    # 2. Migrate data
    connection = op.get_bind()
    connection.execute(
        sa.text("UPDATE users SET full_name = first_name || ' ' || last_name")
    )
    
    # 3. Drop old columns
    op.drop_column('users', 'first_name')
    op.drop_column('users', 'last_name')
```

## Batch Operations (SQLite Compatibility)

SQLite doesn't support many ALTER TABLE operations. Use batch mode:

```python
def upgrade():
    with op.batch_alter_table('users') as batch_op:
        batch_op.add_column(sa.Column('age', sa.Integer()))
        batch_op.drop_column('old_field')
        batch_op.alter_column('name', nullable=False)
```

## Running Raw SQL

```python
def upgrade():
    # For complex operations
    op.execute("""
        CREATE OR REPLACE FUNCTION update_timestamp()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = NOW();
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)
```

## Conditional Migrations

```python
from alembic import context

def upgrade():
    # Check database type
    if context.get_x_argument(as_dictionary=True).get('data_migrate'):
        # Only run if --x data_migrate=true
        migrate_data()
```

## Files

- `data_migration_example.py` - Data migration patterns
- `batch_operations.py` - SQLite-compatible migrations
