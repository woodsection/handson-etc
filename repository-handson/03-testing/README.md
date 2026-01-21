# Step 03: Testing with Fake Repositories

## Goal
Test services using fake repository implementations.

## Run

```bash
python -m pytest test_with_fakes.py -v
```

## Key Patterns

### Fake Repository
```python
class FakeUserRepository:
    def __init__(self):
        self._users = {}
        self._next_id = 1
    
    def save(self, user: User) -> User:
        # Working implementation for tests
        ...
    
    # Test helpers
    def add_user(self, user: User) -> User:
        """Pre-populate for testing"""
        return self.save(user)
```

### Service Tests
```python
def test_register_user():
    repo = FakeUserRepository()
    service = UserService(repo)
    
    user = service.register("alice@example.com", "Alice")
    
    assert user.id is not None
    assert repo.count() == 1
```

## Benefits

1. **No database needed** - Tests run instantly
2. **Full control** - Set up exact state you need
3. **Easy assertions** - Query the fake directly
4. **Reliable** - No flaky tests from external systems

## Files

- `fakes.py` - Fake repository implementations
- `service.py` - Service to test
- `test_with_fakes.py` - Tests using fakes
