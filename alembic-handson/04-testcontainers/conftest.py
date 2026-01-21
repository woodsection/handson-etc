"""Pytest fixtures for migration testing"""

import pytest
from testcontainers.postgres import PostgresContainer
from sqlalchemy import create_engine, text
from alembic.config import Config
from alembic import command
import os


@pytest.fixture(scope="session")
def postgres_container():
    """Start PostgreSQL container for the test session"""
    with PostgresContainer("postgres:16-alpine") as postgres:
        yield postgres


@pytest.fixture(scope="function")
def database_url(postgres_container):
    """Get database URL from container"""
    return postgres_container.get_connection_url()


@pytest.fixture(scope="function")
def alembic_config(database_url, tmp_path):
    """Create Alembic config pointing to test database"""
    # Create alembic.ini for tests
    config = Config()
    config.set_main_option("script_location", "../01-setup/alembic")
    config.set_main_option("sqlalchemy.url", database_url)
    return config


@pytest.fixture
def engine(database_url):
    """SQLAlchemy engine for assertions"""
    return create_engine(database_url)
