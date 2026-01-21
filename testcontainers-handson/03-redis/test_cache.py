"""Cache and Redis Utility Tests"""

import time
import pytest
from cache import RedisCache, RateLimiter, SessionStore


class TestRedisCache:
    """Test RedisCache implementation"""
    
    @pytest.fixture
    def cache(self, redis_client):
        return RedisCache(redis_client, prefix="test")
    
    def test_set_and_get(self, cache):
        """Basic set and get"""
        cache.set("key", "value")
        assert cache.get("key") == "value"
    
    def test_get_nonexistent(self, cache):
        """Get returns None for nonexistent key"""
        assert cache.get("nonexistent") is None
    
    def test_set_with_ttl(self, cache):
        """Set with TTL"""
        cache.set("temp", "value", ttl=1)
        assert cache.get("temp") == "value"
        
        time.sleep(1.5)
        assert cache.get("temp") is None
    
    def test_json_serialization(self, cache):
        """Complex objects are JSON serialized"""
        data = {
            "name": "Alice",
            "scores": [100, 95, 88],
            "metadata": {"level": 5}
        }
        
        cache.set("user", data)
        result = cache.get("user")
        
        assert result == data
    
    def test_delete(self, cache):
        """Delete a key"""
        cache.set("to-delete", "value")
        assert cache.exists("to-delete")
        
        result = cache.delete("to-delete")
        assert result is True
        assert not cache.exists("to-delete")
    
    def test_delete_nonexistent(self, cache):
        """Delete nonexistent key returns False"""
        result = cache.delete("nonexistent")
        assert result is False
    
    def test_exists(self, cache):
        """Check key existence"""
        assert not cache.exists("key")
        
        cache.set("key", "value")
        assert cache.exists("key")
    
    def test_get_or_set(self, cache):
        """Get or set pattern"""
        call_count = 0
        
        def factory():
            nonlocal call_count
            call_count += 1
            return "computed-value"
        
        # First call - factory should be called
        result = cache.get_or_set("computed", factory)
        assert result == "computed-value"
        assert call_count == 1
        
        # Second call - should use cached value
        result = cache.get_or_set("computed", factory)
        assert result == "computed-value"
        assert call_count == 1  # Factory not called again
    
    def test_clear_prefix(self, cache, redis_client):
        """Clear all keys with prefix"""
        cache.set("user:1", "alice")
        cache.set("user:2", "bob")
        cache.set("product:1", "widget")
        
        deleted = cache.clear_prefix("user")
        
        assert deleted == 2
        assert not cache.exists("user:1")
        assert not cache.exists("user:2")
        assert cache.exists("product:1")


class TestRateLimiter:
    """Test RateLimiter"""
    
    @pytest.fixture
    def limiter(self, redis_client):
        return RateLimiter(redis_client)
    
    def test_allows_under_limit(self, limiter):
        """Requests under limit are allowed"""
        for i in range(5):
            assert limiter.is_allowed("user:1", max_requests=5, window_seconds=60)
    
    def test_blocks_over_limit(self, limiter):
        """Requests over limit are blocked"""
        # Use up the limit
        for i in range(5):
            limiter.is_allowed("user:2", max_requests=5, window_seconds=60)
        
        # Next request should be blocked
        assert not limiter.is_allowed("user:2", max_requests=5, window_seconds=60)
    
    def test_different_users_independent(self, limiter):
        """Different users have independent limits"""
        # User A uses all requests
        for i in range(3):
            limiter.is_allowed("user-a", max_requests=3, window_seconds=60)
        
        # User B should still have requests
        assert limiter.is_allowed("user-b", max_requests=3, window_seconds=60)
    
    def test_window_resets(self, limiter):
        """Limit resets after window expires"""
        # Use up limit with 1 second window
        for i in range(3):
            limiter.is_allowed("user:3", max_requests=3, window_seconds=1)
        
        assert not limiter.is_allowed("user:3", max_requests=3, window_seconds=1)
        
        # Wait for window to reset
        time.sleep(1.5)
        
        # Should be allowed again
        assert limiter.is_allowed("user:3", max_requests=3, window_seconds=1)
    
    def test_get_remaining(self, limiter):
        """Get remaining requests"""
        assert limiter.get_remaining("user:4", max_requests=5) == 5
        
        limiter.is_allowed("user:4", max_requests=5, window_seconds=60)
        limiter.is_allowed("user:4", max_requests=5, window_seconds=60)
        
        assert limiter.get_remaining("user:4", max_requests=5) == 3
    
    def test_reset(self, limiter):
        """Reset rate limit"""
        # Use some requests
        for i in range(3):
            limiter.is_allowed("user:5", max_requests=5, window_seconds=60)
        
        # Reset
        limiter.reset("user:5")
        
        # Should have full limit again
        assert limiter.get_remaining("user:5", max_requests=5) == 5


class TestSessionStore:
    """Test SessionStore"""
    
    @pytest.fixture
    def sessions(self, redis_client):
        return SessionStore(redis_client, ttl=60)
    
    def test_create_and_get(self, sessions):
        """Create and retrieve session"""
        data = {"user_id": 123, "role": "admin"}
        sessions.create("sess-1", data)
        
        result = sessions.get("sess-1")
        assert result == data
    
    def test_get_nonexistent(self, sessions):
        """Get nonexistent session returns None"""
        assert sessions.get("nonexistent") is None
    
    def test_update(self, sessions):
        """Update session data"""
        sessions.create("sess-2", {"count": 1})
        
        result = sessions.update("sess-2", {"count": 2})
        assert result is True
        
        data = sessions.get("sess-2")
        assert data == {"count": 2}
    
    def test_update_nonexistent(self, sessions):
        """Update nonexistent session returns False"""
        result = sessions.update("nonexistent", {"data": "value"})
        assert result is False
    
    def test_delete(self, sessions):
        """Delete session"""
        sessions.create("sess-3", {"data": "value"})
        
        result = sessions.delete("sess-3")
        assert result is True
        
        assert sessions.get("sess-3") is None
    
    def test_delete_nonexistent(self, sessions):
        """Delete nonexistent session returns False"""
        result = sessions.delete("nonexistent")
        assert result is False
    
    def test_session_expires(self, redis_client):
        """Session expires after TTL"""
        sessions = SessionStore(redis_client, ttl=1)
        sessions.create("temp-sess", {"data": "value"})
        
        assert sessions.get("temp-sess") is not None
        
        time.sleep(1.5)
        
        assert sessions.get("temp-sess") is None
    
    def test_refresh(self, sessions, redis_client):
        """Refresh extends session TTL"""
        sessions.create("sess-4", {"data": "value"})
        
        # Check initial TTL
        key = "session:sess-4"
        initial_ttl = redis_client.ttl(key)
        
        # Wait a bit
        time.sleep(1)
        
        # Refresh
        sessions.refresh("sess-4")
        
        # TTL should be reset
        new_ttl = redis_client.ttl(key)
        assert new_ttl >= initial_ttl
