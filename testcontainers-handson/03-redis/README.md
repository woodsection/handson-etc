# Step 03: Redis Integration Tests

## Goal
Test caching and Redis operations with real Redis.

## Run

```bash
python -m pytest test_redis.py -v
```

## Key Patterns

### 1. Redis Container
```python
from testcontainers.redis import RedisContainer

with RedisContainer("redis:7-alpine") as redis:
    client = redis.get_client()
    # or get connection URL for libraries that need it
    url = f"redis://{redis.get_container_host_ip()}:{redis.get_exposed_port(6379)}"
```

### 2. Testing Cache Operations
```python
def test_cache_set_get(redis_client):
    cache = RedisCache(redis_client)
    cache.set("key", "value", ttl=60)
    assert cache.get("key") == "value"
```

### 3. Testing TTL/Expiration
```python
def test_key_expires(redis_client):
    redis_client.setex("temp", 1, "value")  # 1 second TTL
    time.sleep(1.5)
    assert redis_client.get("temp") is None
```

## Files

- `cache.py` - Redis cache implementation
- `conftest.py` - Redis fixtures
- `test_redis.py` - Redis operation tests
- `test_cache.py` - Cache layer tests
