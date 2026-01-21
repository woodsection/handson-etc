"""Example migration showing common operations

This is a TEMPLATE - not a real migration file.
Real migrations go in alembic/versions/
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers
revision = 'example123'
down_revision = 'previous123'
branch_labels = None
depends_on = None


def upgrade():
    # ============================================================
    # CREATE TABLE
    # ============================================================
    op.create_table(
        'products',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('price', sa.Numeric(10, 2), nullable=False),
        sa.Column('category_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id')
    )
    
    # ============================================================
    # ADD COLUMN
    # ============================================================
    op.add_column('users', sa.Column('phone', sa.String(20), nullable=True))
    
    # ============================================================
    # ALTER COLUMN
    # ============================================================
    # Change column type
    op.alter_column(
        'products',
        'name',
        type_=sa.String(300),
        existing_type=sa.String(200)
    )
    
    # Make column non-nullable (with default for existing rows)
    op.execute("UPDATE products SET category_id = 1 WHERE category_id IS NULL")
    op.alter_column('products', 'category_id', nullable=False)
    
    # ============================================================
    # CREATE INDEX
    # ============================================================
    op.create_index('ix_products_name', 'products', ['name'])
    op.create_index('ix_products_category', 'products', ['category_id'])
    
    # Unique index
    op.create_index('ix_users_phone', 'users', ['phone'], unique=True)
    
    # ============================================================
    # ADD FOREIGN KEY
    # ============================================================
    op.create_foreign_key(
        'fk_products_category',  # constraint name
        'products',              # source table
        'categories',            # target table
        ['category_id'],         # source columns
        ['id']                   # target columns
    )
    
    # ============================================================
    # DROP COLUMN
    # ============================================================
    op.drop_column('users', 'deprecated_field')
    
    # ============================================================
    # RENAME
    # ============================================================
    op.rename_table('old_name', 'new_name')
    op.alter_column('users', 'username', new_column_name='user_name')


def downgrade():
    # Reverse operations in reverse order
    
    op.alter_column('users', 'user_name', new_column_name='username')
    op.rename_table('new_name', 'old_name')
    
    op.add_column('users', sa.Column('deprecated_field', sa.String()))
    
    op.drop_constraint('fk_products_category', 'products', type_='foreignkey')
    
    op.drop_index('ix_users_phone', 'users')
    op.drop_index('ix_products_category', 'products')
    op.drop_index('ix_products_name', 'products')
    
    op.alter_column('products', 'category_id', nullable=True)
    op.alter_column('products', 'name', type_=sa.String(200))
    
    op.drop_column('users', 'phone')
    
    op.drop_table('products')
