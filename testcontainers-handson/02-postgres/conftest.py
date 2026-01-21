"""Shared pytest fixtures for PostgreSQL tests"""

import pytest
from testcontainers.postgres import PostgresContainer
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from models import Base


@pytest.fixture(scope="session")
def postgres():
    """
    Session-scoped PostgreSQL container.
    
    Starts once per test session, shared across all tests.
    Much faster than starting a new container per test.
    """
    with PostgresContainer("postgres:16-alpine") as container:
        yield container


@pytest.fixture(scope="session")
def engine(postgres):
    """
    Session-scoped SQLAlchemy engine.
    
    Creates tables once at session start.
    """
    engine = create_engine(postgres.get_connection_url())
    
    # Create all tables
    Base.metadata.create_all(engine)
    
    yield engine
    
    # Clean up
    engine.dispose()


@pytest.fixture
def session(engine):
    """
    Per-test database session with automatic rollback.
    
    Each test runs in a transaction that gets rolled back,
    ensuring test isolation without recreating the schema.
    """
    connection = engine.connect()
    transaction = connection.begin()
    
    session = Session(bind=connection)
    
    yield session
    
    # Rollback the transaction - undoes all changes
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def user_factory(session):
    """Factory for creating test users"""
    from models import User
    
    def create_user(email: str = None, name: str = "Test User") -> User:
        if email is None:
            import uuid
            email = f"test-{uuid.uuid4().hex[:8]}@example.com"
        
        user = User(email=email, name=name)
        session.add(user)
        session.flush()
        return user
    
    return create_user


@pytest.fixture
def post_factory(session):
    """Factory for creating test posts"""
    from models import Post
    
    def create_post(
        author_id: int,
        title: str = "Test Post",
        content: str = "Test content",
        published: bool = False
    ) -> Post:
        post = Post(
            title=title,
            content=content,
            published=published,
            author_id=author_id
        )
        session.add(post)
        session.flush()
        return post
    
    return create_post
