"""Redis Operation Tests"""

import time
import pytest


class TestBasicOperations:
    """Test basic Redis operations"""
    
    def test_set_and_get(self, redis_client):
        """Set and get string value"""
        redis_client.set("key", "value")
        result = redis_client.get("key")
        assert result == b"value"
    
    def test_get_nonexistent(self, redis_client):
        """Get returns None for nonexistent key"""
        result = redis_client.get("nonexistent")
        assert result is None
    
    def test_delete(self, redis_client):
        """Delete a key"""
        redis_client.set("to-delete", "value")
        assert redis_client.exists("to-delete")
        
        redis_client.delete("to-delete")
        assert not redis_client.exists("to-delete")
    
    def test_incr_decr(self, redis_client):
        """Increment and decrement"""
        redis_client.set("counter", 10)
        
        result = redis_client.incr("counter")
        assert result == 11
        
        result = redis_client.decr("counter", 5)
        assert result == 6
    
    def test_incr_creates_key(self, redis_client):
        """Incr creates key if doesn't exist"""
        result = redis_client.incr("new-counter")
        assert result == 1


class TestExpiration:
    """Test key expiration/TTL"""
    
    def test_setex(self, redis_client):
        """Set with expiration"""
        redis_client.setex("temp", 2, "value")
        
        # Key exists immediately
        assert redis_client.get("temp") == b"value"
        
        # Wait for expiration
        time.sleep(2.5)
        
        # Key should be gone
        assert redis_client.get("temp") is None
    
    def test_ttl(self, redis_client):
        """Get remaining TTL"""
        redis_client.setex("ttl-test", 100, "value")
        
        ttl = redis_client.ttl("ttl-test")
        assert 95 <= ttl <= 100
    
    def test_expire(self, redis_client):
        """Set expiration on existing key"""
        redis_client.set("expire-test", "value")
        
        # No expiration initially
        assert redis_client.ttl("expire-test") == -1
        
        # Set expiration
        redis_client.expire("expire-test", 60)
        assert redis_client.ttl("expire-test") > 0
    
    def test_persist(self, redis_client):
        """Remove expiration from key"""
        redis_client.setex("persist-test", 60, "value")
        assert redis_client.ttl("persist-test") > 0
        
        redis_client.persist("persist-test")
        assert redis_client.ttl("persist-test") == -1


class TestHashOperations:
    """Test Redis hash operations"""
    
    def test_hset_hget(self, redis_client):
        """Set and get hash field"""
        redis_client.hset("user:1", "name", "Alice")
        redis_client.hset("user:1", "email", "alice@example.com")
        
        assert redis_client.hget("user:1", "name") == b"Alice"
        assert redis_client.hget("user:1", "email") == b"alice@example.com"
    
    def test_hgetall(self, redis_client):
        """Get all hash fields"""
        redis_client.hset("user:2", mapping={
            "name": "Bob",
            "email": "bob@example.com",
            "role": "admin"
        })
        
        result = redis_client.hgetall("user:2")
        assert result == {
            b"name": b"Bob",
            b"email": b"bob@example.com",
            b"role": b"admin"
        }
    
    def test_hincrby(self, redis_client):
        """Increment hash field"""
        redis_client.hset("stats", "views", 100)
        
        result = redis_client.hincrby("stats", "views", 5)
        assert result == 105
    
    def test_hdel(self, redis_client):
        """Delete hash field"""
        redis_client.hset("obj", mapping={"a": "1", "b": "2"})
        
        redis_client.hdel("obj", "a")
        
        assert redis_client.hget("obj", "a") is None
        assert redis_client.hget("obj", "b") == b"2"


class TestListOperations:
    """Test Redis list operations"""
    
    def test_lpush_lrange(self, redis_client):
        """Push and get list"""
        redis_client.lpush("mylist", "c", "b", "a")  # Pushes in reverse
        
        result = redis_client.lrange("mylist", 0, -1)
        assert result == [b"a", b"b", b"c"]
    
    def test_rpush(self, redis_client):
        """Push to right of list"""
        redis_client.rpush("queue", "first", "second", "third")
        
        result = redis_client.lrange("queue", 0, -1)
        assert result == [b"first", b"second", b"third"]
    
    def test_lpop_rpop(self, redis_client):
        """Pop from list"""
        redis_client.rpush("q", "a", "b", "c")
        
        assert redis_client.lpop("q") == b"a"
        assert redis_client.rpop("q") == b"c"
        assert redis_client.lrange("q", 0, -1) == [b"b"]
    
    def test_llen(self, redis_client):
        """Get list length"""
        redis_client.rpush("sized", "a", "b", "c")
        assert redis_client.llen("sized") == 3


class TestSetOperations:
    """Test Redis set operations"""
    
    def test_sadd_smembers(self, redis_client):
        """Add and get set members"""
        redis_client.sadd("tags", "python", "redis", "testing")
        
        result = redis_client.smembers("tags")
        assert result == {b"python", b"redis", b"testing"}
    
    def test_sismember(self, redis_client):
        """Check set membership"""
        redis_client.sadd("colors", "red", "green", "blue")
        
        assert redis_client.sismember("colors", "red")
        assert not redis_client.sismember("colors", "yellow")
    
    def test_sinter(self, redis_client):
        """Set intersection"""
        redis_client.sadd("set1", "a", "b", "c")
        redis_client.sadd("set2", "b", "c", "d")
        
        result = redis_client.sinter("set1", "set2")
        assert result == {b"b", b"c"}
    
    def test_sunion(self, redis_client):
        """Set union"""
        redis_client.sadd("s1", "a", "b")
        redis_client.sadd("s2", "c", "d")
        
        result = redis_client.sunion("s1", "s2")
        assert result == {b"a", b"b", b"c", b"d"}


class TestSortedSetOperations:
    """Test Redis sorted set operations"""
    
    def test_zadd_zrange(self, redis_client):
        """Add and get sorted set"""
        redis_client.zadd("leaderboard", {
            "alice": 100,
            "bob": 80,
            "charlie": 90
        })
        
        # Get by rank (ascending)
        result = redis_client.zrange("leaderboard", 0, -1)
        assert result == [b"bob", b"charlie", b"alice"]
        
        # Get by rank (descending)
        result = redis_client.zrange("leaderboard", 0, -1, desc=True)
        assert result == [b"alice", b"charlie", b"bob"]
    
    def test_zrange_with_scores(self, redis_client):
        """Get sorted set with scores"""
        redis_client.zadd("scores", {"a": 1, "b": 2, "c": 3})
        
        result = redis_client.zrange("scores", 0, -1, withscores=True)
        assert result == [(b"a", 1.0), (b"b", 2.0), (b"c", 3.0)]
    
    def test_zincrby(self, redis_client):
        """Increment sorted set score"""
        redis_client.zadd("points", {"player": 10})
        
        result = redis_client.zincrby("points", 5, "player")
        assert result == 15.0
    
    def test_zrangebyscore(self, redis_client):
        """Get by score range"""
        redis_client.zadd("temps", {
            "mon": 20,
            "tue": 22,
            "wed": 25,
            "thu": 18,
            "fri": 23
        })
        
        # Temperatures between 20 and 23
        result = redis_client.zrangebyscore("temps", 20, 23)
        assert set(result) == {b"mon", b"tue", b"fri"}
