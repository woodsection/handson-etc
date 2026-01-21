"""Data Migration Example

Scenario: Split 'name' into 'first_name' and 'last_name'
"""

from alembic import op
import sqlalchemy as sa


revision = 'data_migration_example'
down_revision = 'previous'
branch_labels = None
depends_on = None


def upgrade():
    # Step 1: Add new columns
    op.add_column('users', sa.Column('first_name', sa.String(100)))
    op.add_column('users', sa.Column('last_name', sa.String(100)))
    
    # Step 2: Migrate data
    # Get connection for data operations
    connection = op.get_bind()
    
    # Fetch all users
    users = connection.execute(sa.text("SELECT id, name FROM users"))
    
    # Update each user
    for user in users:
        parts = user.name.split(' ', 1) if user.name else ['', '']
        first_name = parts[0]
        last_name = parts[1] if len(parts) > 1 else ''
        
        connection.execute(
            sa.text(
                "UPDATE users SET first_name = :first, last_name = :last WHERE id = :id"
            ),
            {"first": first_name, "last": last_name, "id": user.id}
        )
    
    # Step 3: Make new columns required
    op.alter_column('users', 'first_name', nullable=False)
    
    # Step 4: Drop old column
    op.drop_column('users', 'name')


def downgrade():
    # Step 1: Add back old column
    op.add_column('users', sa.Column('name', sa.String(200)))
    
    # Step 2: Migrate data back
    connection = op.get_bind()
    connection.execute(
        sa.text(
            "UPDATE users SET name = first_name || ' ' || last_name"
        )
    )
    
    # Step 3: Drop new columns
    op.drop_column('users', 'last_name')
    op.drop_column('users', 'first_name')
