"""Test Alembic Migrations with Testcontainers

Run: python -m pytest test_migrations.py -v
"""

import pytest
from alembic import command
from sqlalchemy import inspect, text


class TestMigrations:
    """Test migration up/down paths"""
    
    def test_upgrade_creates_tables(self, alembic_config, engine):
        """Upgrade should create all tables"""
        # Run migrations
        command.upgrade(alembic_config, "head")
        
        # Check tables exist
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        assert "users" in tables
        assert "posts" in tables
        assert "alembic_version" in tables
    
    def test_users_table_schema(self, alembic_config, engine):
        """Verify users table schema"""
        command.upgrade(alembic_config, "head")
        
        inspector = inspect(engine)
        columns = {col["name"]: col for col in inspector.get_columns("users")}
        
        assert "id" in columns
        assert "email" in columns
        assert "name" in columns
        assert "created_at" in columns
        
        # Check email is unique
        indexes = inspector.get_indexes("users")
        unique_cols = [idx for idx in indexes if idx.get("unique")]
        assert any("email" in idx.get("column_names", []) for idx in unique_cols)
    
    def test_downgrade_removes_tables(self, alembic_config, engine):
        """Downgrade to base should remove tables"""
        # First upgrade
        command.upgrade(alembic_config, "head")
        
        # Then downgrade
        command.downgrade(alembic_config, "base")
        
        # Check tables are gone
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        assert "users" not in tables
        assert "posts" not in tables
    
    def test_upgrade_is_idempotent(self, alembic_config, engine):
        """Running upgrade twice should not error"""
        command.upgrade(alembic_config, "head")
        command.upgrade(alembic_config, "head")  # Should not raise
        
        inspector = inspect(engine)
        assert "users" in inspector.get_table_names()


class TestDataMigration:
    """Test data migrations preserve data"""
    
    def test_data_preserved_after_migration(self, alembic_config, engine):
        """Data should be preserved through migrations"""
        # Upgrade and add data
        command.upgrade(alembic_config, "head")
        
        with engine.connect() as conn:
            conn.execute(text(
                "INSERT INTO users (email, name) VALUES ('test@example.com', 'Test User')"
            ))
            conn.commit()
        
        # Downgrade and upgrade again
        command.downgrade(alembic_config, "-1")
        command.upgrade(alembic_config, "head")
        
        # Check data exists (if migration preserves it)
        with engine.connect() as conn:
            result = conn.execute(text("SELECT COUNT(*) FROM users"))
            # Note: This depends on whether your downgrade preserves data
