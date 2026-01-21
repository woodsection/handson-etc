"""Basic Testcontainers Examples"""

import pytest
from testcontainers.postgres import PostgresContainer
from testcontainers.redis import RedisContainer
import sqlalchemy


class TestPostgresContainer:
    """PostgreSQL container tests"""
    
    def test_postgres_starts(self):
        """Container starts and accepts connections"""
        with PostgresContainer("postgres:16-alpine") as postgres:
            engine = sqlalchemy.create_engine(postgres.get_connection_url())
            with engine.connect() as conn:
                result = conn.execute(sqlalchemy.text("SELECT 1"))
                assert result.scalar() == 1
    
    def test_postgres_isolation(self):
        """Each test gets a fresh container"""
        with PostgresContainer("postgres:16-alpine") as postgres:
            engine = sqlalchemy.create_engine(postgres.get_connection_url())
            with engine.connect() as conn:
                # Create a table
                conn.execute(sqlalchemy.text(
                    "CREATE TABLE test_table (id INT)"
                ))
                conn.execute(sqlalchemy.text(
                    "INSERT INTO test_table VALUES (1)"
                ))
                conn.commit()
    
    def test_table_does_not_exist(self):
        """Previous test's table doesn't exist"""
        with PostgresContainer("postgres:16-alpine") as postgres:
            engine = sqlalchemy.create_engine(postgres.get_connection_url())
            with engine.connect() as conn:
                # This table shouldn't exist
                result = conn.execute(sqlalchemy.text(
                    "SELECT table_name FROM information_schema.tables "
                    "WHERE table_name = 'test_table'"
                ))
                assert result.fetchone() is None


class TestRedisContainer:
    """Redis container tests"""
    
    def test_redis_starts(self):
        """Redis container starts"""
        with RedisContainer("redis:7-alpine") as redis:
            client = redis.get_client()
            client.set("key", "value")
            assert client.get("key") == b"value"


class TestContainerFixture:
    """Using containers as pytest fixtures"""
    
    @pytest.fixture
    def postgres(self):
        """Postgres container fixture"""
        with PostgresContainer("postgres:16-alpine") as container:
            yield container
    
    def test_with_fixture(self, postgres):
        """Use container from fixture"""
        engine = sqlalchemy.create_engine(postgres.get_connection_url())
        with engine.connect() as conn:
            result = conn.execute(sqlalchemy.text("SELECT version()"))
            version = result.scalar()
            assert "PostgreSQL 16" in version
