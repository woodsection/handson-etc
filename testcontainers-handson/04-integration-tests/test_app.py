"""
Full Application Integration Tests

Tests the complete application with:
- Real PostgreSQL for persistence
- Real Redis for caching
- Transaction-based test isolation
"""

import json
import pytest


class TestUserServiceCreate:
    """Test user creation"""
    
    def test_create_user(self, user_service):
        """Create a new user"""
        user = user_service.create_user(
            email="alice@example.com",
            name="Alice"
        )
        
        assert user.id is not None
        assert user.email == "alice@example.com"
        assert user.name == "Alice"
        assert user.created_at is not None
    
    def test_create_user_populates_cache(self, user_service, redis_client):
        """Creating a user also populates the cache"""
        user = user_service.create_user(
            email="bob@example.com",
            name="Bob"
        )
        
        # Check cache was populated
        cache_key = f"test:user:{user.id}"
        cached = redis_client.get(cache_key)
        
        assert cached is not None
        cached_data = json.loads(cached)
        assert cached_data["email"] == "bob@example.com"
    
    def test_create_duplicate_email_fails(self, user_service):
        """Cannot create two users with same email"""
        user_service.create_user(email="unique@example.com", name="First")
        
        with pytest.raises(Exception):  # IntegrityError
            user_service.create_user(email="unique@example.com", name="Second")


class TestUserServiceRead:
    """Test user retrieval"""
    
    def test_get_user_by_id(self, user_service, sample_user):
        """Get user by ID"""
        user = user_service.get_user(sample_user.id)
        
        assert user is not None
        assert user.id == sample_user.id
        assert user.email == sample_user.email
    
    def test_get_user_returns_cached(self, user_service, sample_user, redis_client):
        """Second fetch should use cache"""
        # First fetch - populates cache
        user_service.get_user(sample_user.id)
        
        # Modify cache directly to verify it's being used
        cache_key = f"test:user:{sample_user.id}"
        cached_data = json.loads(redis_client.get(cache_key))
        cached_data["name"] = "CACHED"
        redis_client.set(cache_key, json.dumps(cached_data))
        
        # Second fetch - should return cached version
        user = user_service.get_user(sample_user.id)
        
        assert user.name == "CACHED"
    
    def test_get_nonexistent_user(self, user_service):
        """Get nonexistent user returns None"""
        user = user_service.get_user(99999)
        assert user is None
    
    def test_get_user_by_email(self, user_service, sample_user):
        """Get user by email"""
        user = user_service.get_user_by_email(sample_user.email)
        
        assert user is not None
        assert user.id == sample_user.id
    
    def test_get_user_by_email_not_found(self, user_service):
        """Get user by nonexistent email returns None"""
        user = user_service.get_user_by_email("nonexistent@example.com")
        assert user is None
    
    def test_list_users(self, user_service, multiple_users):
        """List all users"""
        users = user_service.list_users()
        
        assert len(users) == 5
    
    def test_list_users_with_limit(self, user_service, multiple_users):
        """List users with limit"""
        users = user_service.list_users(limit=2)
        
        assert len(users) == 2
    
    def test_list_users_empty(self, user_service):
        """List users when empty"""
        users = user_service.list_users()
        
        assert users == []


class TestUserServiceUpdate:
    """Test user updates"""
    
    def test_update_user(self, user_service, sample_user):
        """Update user name"""
        updated = user_service.update_user(sample_user.id, "New Name")
        
        assert updated is not None
        assert updated.name == "New Name"
        assert updated.email == sample_user.email  # Email unchanged
    
    def test_update_invalidates_cache(self, user_service, sample_user, redis_client):
        """Update invalidates cache"""
        # Ensure user is cached
        user_service.get_user(sample_user.id)
        cache_key = f"test:user:{sample_user.id}"
        assert redis_client.exists(cache_key)
        
        # Update user
        user_service.update_user(sample_user.id, "Updated Name")
        
        # Cache should be invalidated
        assert not redis_client.exists(cache_key)
    
    def test_update_nonexistent_user(self, user_service):
        """Update nonexistent user returns None"""
        result = user_service.update_user(99999, "Name")
        assert result is None


class TestUserServiceDelete:
    """Test user deletion"""
    
    def test_delete_user(self, user_service, sample_user):
        """Delete a user"""
        result = user_service.delete_user(sample_user.id)
        
        assert result is True
        
        # User should be gone
        user = user_service.get_user(sample_user.id)
        assert user is None
    
    def test_delete_invalidates_cache(self, user_service, sample_user, redis_client):
        """Delete invalidates cache"""
        # Ensure user is cached
        user_service.get_user(sample_user.id)
        cache_key = f"test:user:{sample_user.id}"
        assert redis_client.exists(cache_key)
        
        # Delete user
        user_service.delete_user(sample_user.id)
        
        # Cache should be invalidated
        assert not redis_client.exists(cache_key)
    
    def test_delete_nonexistent_user(self, user_service):
        """Delete nonexistent user returns False"""
        result = user_service.delete_user(99999)
        assert result is False


class TestCacheConsistency:
    """Test cache consistency scenarios"""
    
    def test_cache_miss_fetches_from_db(self, user_service, sample_user, redis_client):
        """Cache miss falls back to database"""
        cache_key = f"test:user:{sample_user.id}"
        
        # Ensure nothing is cached
        redis_client.delete(cache_key)
        
        # Fetch should work (from database)
        user = user_service.get_user(sample_user.id)
        
        assert user is not None
        assert user.id == sample_user.id
        
        # And cache should now be populated
        assert redis_client.exists(cache_key)
    
    def test_stale_cache_after_direct_db_update(self, user_service, sample_user, session, redis_client):
        """
        Demonstrates cache staleness issue.
        
        If someone updates the database directly (bypassing the service),
        the cache becomes stale. This test shows the problem.
        """
        # Cache the user
        user_service.get_user(sample_user.id)
        
        # Update database directly (bypassing service/cache)
        from app import UserModel
        db_user = session.get(UserModel, sample_user.id)
        db_user.name = "DIRECTLY UPDATED"
        session.flush()
        
        # Cache still has old value
        user = user_service.get_user(sample_user.id)
        assert user.name != "DIRECTLY UPDATED"  # Stale cache!
        
        # To fix: invalidate cache or use cache TTL
        cache_key = f"test:user:{sample_user.id}"
        redis_client.delete(cache_key)
        
        # Now we get fresh data
        user = user_service.get_user(sample_user.id)
        assert user.name == "DIRECTLY UPDATED"


class TestTransactionIsolation:
    """Verify test isolation works correctly"""
    
    def test_create_user_first(self, user_service):
        """Create a user in first test"""
        user = user_service.create_user(
            email="isolation@example.com",
            name="Isolation Test"
        )
        assert user.id is not None
    
    def test_user_not_visible_second(self, user_service):
        """User from previous test should not exist"""
        user = user_service.get_user_by_email("isolation@example.com")
        
        # Previous test's transaction was rolled back
        assert user is None


class TestConcurrentContainers:
    """Verify both containers work together"""
    
    def test_database_and_cache_both_work(self, session, redis_client):
        """Both Postgres and Redis are accessible"""
        from sqlalchemy import text
        
        # Database works
        result = session.execute(text("SELECT 1")).scalar()
        assert result == 1
        
        # Redis works
        redis_client.set("test", "value")
        assert redis_client.get("test") == b"value"
    
    def test_full_workflow(self, user_service, redis_client):
        """Complete workflow using both database and cache"""
        # Create
        user = user_service.create_user(
            email="workflow@example.com",
            name="Workflow User"
        )
        
        # Read (cache hit)
        fetched = user_service.get_user(user.id)
        assert fetched.email == user.email
        
        # Update (invalidates cache)
        updated = user_service.update_user(user.id, "Updated Workflow")
        assert updated.name == "Updated Workflow"
        
        # Read again (cache miss, fetches from DB)
        refetched = user_service.get_user(user.id)
        assert refetched.name == "Updated Workflow"
        
        # Delete
        deleted = user_service.delete_user(user.id)
        assert deleted is True
        
        # Verify gone
        gone = user_service.get_user(user.id)
        assert gone is None
