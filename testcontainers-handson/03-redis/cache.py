"""Redis Cache Implementation"""

import json
from typing import Any, Optional, Protocol
from datetime import timedelta
from redis import Redis


class CacheProtocol(Protocol):
    """Cache interface"""
    
    def get(self, key: str) -> Optional[Any]: ...
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None: ...
    def delete(self, key: str) -> bool: ...
    def exists(self, key: str) -> bool: ...


class RedisCache:
    """Redis-backed cache with JSON serialization"""
    
    def __init__(self, client: Redis, prefix: str = "cache"):
        self.client = client
        self.prefix = prefix
    
    def _key(self, key: str) -> str:
        """Prefix the key"""
        return f"{self.prefix}:{key}"
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        data = self.client.get(self._key(key))
        if data is None:
            return None
        return json.loads(data)
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set value in cache with optional TTL in seconds"""
        data = json.dumps(value)
        if ttl:
            self.client.setex(self._key(key), ttl, data)
        else:
            self.client.set(self._key(key), data)
    
    def delete(self, key: str) -> bool:
        """Delete key from cache. Returns True if key existed."""
        return self.client.delete(self._key(key)) > 0
    
    def exists(self, key: str) -> bool:
        """Check if key exists"""
        return self.client.exists(self._key(key)) > 0
    
    def get_or_set(self, key: str, factory, ttl: Optional[int] = None) -> Any:
        """
        Get from cache, or call factory and cache result.
        
        Args:
            key: Cache key
            factory: Callable that produces the value if not cached
            ttl: Time to live in seconds
        """
        value = self.get(key)
        if value is not None:
            return value
        
        value = factory()
        self.set(key, value, ttl)
        return value
    
    def clear_prefix(self, prefix: str) -> int:
        """Clear all keys matching prefix pattern"""
        pattern = f"{self.prefix}:{prefix}*"
        keys = list(self.client.scan_iter(match=pattern))
        if keys:
            return self.client.delete(*keys)
        return 0


class RateLimiter:
    """Simple rate limiter using Redis"""
    
    def __init__(self, client: Redis, prefix: str = "ratelimit"):
        self.client = client
        self.prefix = prefix
    
    def _key(self, identifier: str) -> str:
        return f"{self.prefix}:{identifier}"
    
    def is_allowed(self, identifier: str, max_requests: int, window_seconds: int) -> bool:
        """
        Check if request is allowed under rate limit.
        
        Args:
            identifier: Unique identifier (e.g., user_id, IP)
            max_requests: Maximum requests allowed
            window_seconds: Time window in seconds
        
        Returns:
            True if request is allowed, False if rate limited
        """
        key = self._key(identifier)
        
        # Increment counter
        current = self.client.incr(key)
        
        # Set expiry on first request
        if current == 1:
            self.client.expire(key, window_seconds)
        
        return current <= max_requests
    
    def get_remaining(self, identifier: str, max_requests: int) -> int:
        """Get remaining requests for identifier"""
        key = self._key(identifier)
        current = self.client.get(key)
        if current is None:
            return max_requests
        return max(0, max_requests - int(current))
    
    def reset(self, identifier: str) -> None:
        """Reset rate limit for identifier"""
        self.client.delete(self._key(identifier))


class SessionStore:
    """Session storage using Redis"""
    
    def __init__(self, client: Redis, ttl: int = 3600, prefix: str = "session"):
        self.client = client
        self.ttl = ttl
        self.prefix = prefix
    
    def _key(self, session_id: str) -> str:
        return f"{self.prefix}:{session_id}"
    
    def create(self, session_id: str, data: dict) -> None:
        """Create a new session"""
        key = self._key(session_id)
        self.client.setex(key, self.ttl, json.dumps(data))
    
    def get(self, session_id: str) -> Optional[dict]:
        """Get session data"""
        key = self._key(session_id)
        data = self.client.get(key)
        if data is None:
            return None
        return json.loads(data)
    
    def update(self, session_id: str, data: dict) -> bool:
        """Update session data, returns False if session doesn't exist"""
        key = self._key(session_id)
        if not self.client.exists(key):
            return False
        
        # Update and refresh TTL
        self.client.setex(key, self.ttl, json.dumps(data))
        return True
    
    def delete(self, session_id: str) -> bool:
        """Delete session"""
        return self.client.delete(self._key(session_id)) > 0
    
    def refresh(self, session_id: str) -> bool:
        """Refresh session TTL"""
        key = self._key(session_id)
        return self.client.expire(key, self.ttl)
