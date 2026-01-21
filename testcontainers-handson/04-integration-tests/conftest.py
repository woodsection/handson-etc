"""
Multi-Container Test Fixtures

Demonstrates:
- Multiple containers working together
- Proper fixture scoping
- Transaction-based test isolation
"""

import pytest
from testcontainers.postgres import PostgresContainer
from testcontainers.redis import RedisContainer
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app import Base, UserRepository, RedisCache, UserService


# --- Container Fixtures (Session-scoped for speed) ---

@pytest.fixture(scope="session")
def postgres():
    """PostgreSQL container - started once per session"""
    with PostgresContainer("postgres:16-alpine") as container:
        yield container


@pytest.fixture(scope="session")
def redis():
    """Redis container - started once per session"""
    with RedisContainer("redis:7-alpine") as container:
        yield container


# --- Database Fixtures ---

@pytest.fixture(scope="session")
def engine(postgres):
    """SQLAlchemy engine with schema created"""
    engine = create_engine(postgres.get_connection_url())
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def session(engine):
    """
    Per-test database session with transaction rollback.
    
    Each test runs in a transaction that gets rolled back,
    ensuring complete isolation without recreating the database.
    """
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def user_repository(session):
    """User repository with test session"""
    return UserRepository(session)


# --- Redis Fixtures ---

@pytest.fixture
def redis_client(redis):
    """
    Per-test Redis client with automatic cleanup.
    
    Flushes the database after each test for isolation.
    """
    client = redis.get_client()
    yield client
    client.flushdb()


@pytest.fixture
def cache(redis_client):
    """Redis cache instance"""
    return RedisCache(redis_client, prefix="test")


# --- Application Fixtures ---

@pytest.fixture
def user_service(user_repository, cache):
    """
    Complete UserService with all dependencies.
    
    This is the main fixture for integration tests.
    """
    return UserService(repository=user_repository, cache=cache)


# --- Test Data Fixtures ---

@pytest.fixture
def sample_user(user_service):
    """Create a sample user for tests"""
    return user_service.create_user(
        email="sample@example.com",
        name="Sample User"
    )


@pytest.fixture
def multiple_users(user_service):
    """Create multiple users for list tests"""
    users = []
    for i in range(5):
        user = user_service.create_user(
            email=f"user{i}@example.com",
            name=f"User {i}"
        )
        users.append(user)
    return users
