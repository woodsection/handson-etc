# Step 03: Dependency Injection with Protocol

## Goal
Use Protocol for clean dependency injection without framework overhead.

## Run

```bash
python di_basics.py
python di_application.py
```

## Key Concepts

### Why Protocol for DI?

1. **No inheritance required** - Third-party classes work automatically
2. **Easy to test** - Create simple fakes, no mock framework needed
3. **Explicit dependencies** - Type hints document what's needed
4. **Flexibility** - Swap implementations without changing code

### Basic Pattern

```python
from typing import Protocol

class EmailService(Protocol):
    def send(self, to: str, subject: str, body: str) -> None: ...

class UserService:
    def __init__(self, email: EmailService):  # Dependency injected
        self.email = email
    
    def welcome_user(self, email: str):
        self.email.send(email, "Welcome!", "Thanks for joining")
```

## Files

- `di_basics.py` - Basic dependency injection patterns
- `di_application.py` - Full application example with DI
