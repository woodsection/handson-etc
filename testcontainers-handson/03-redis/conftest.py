"""Shared fixtures for Redis tests"""

import pytest
from testcontainers.redis import RedisContainer


@pytest.fixture(scope="session")
def redis_container():
    """
    Session-scoped Redis container.
    
    Starts once per test session, shared across all tests.
    """
    with RedisContainer("redis:7-alpine") as container:
        yield container


@pytest.fixture
def redis_client(redis_container):
    """
    Per-test Redis client with automatic cleanup.
    
    Flushes the database after each test for isolation.
    """
    client = redis_container.get_client()
    
    yield client
    
    # Clean up after test
    client.flushdb()


@pytest.fixture
def redis_url(redis_container):
    """Get Redis connection URL"""
    host = redis_container.get_container_host_ip()
    port = redis_container.get_exposed_port(6379)
    return f"redis://{host}:{port}/0"
