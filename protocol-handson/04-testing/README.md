# Step 04: Testing with Protocol

## Goal
Write easy-to-test code using Protocol for mocking and fakes.

## Run

```bash
python -m pytest test_with_fakes.py -v
python -m pytest test_with_mocks.py -v
```

## Key Concepts

### Fakes vs Mocks

**Fakes**: Working implementations for testing
```python
class FakeEmailSender:
    def __init__(self):
        self.sent_emails = []
    
    def send(self, to: str, subject: str, body: str) -> bool:
        self.sent_emails.append({"to": to, "subject": subject, "body": body})
        return True
```

**Mocks**: Track calls, can be auto-generated
```python
from unittest.mock import Mock

email_sender = Mock()
email_sender.send.return_value = True

service.send_notification()

email_sender.send.assert_called_once_with("user@example.com", "Hello", "Body")
```

### When to Use Which

| Use Fakes | Use Mocks |
|-----------|-----------|
| Need working behavior | Just verify calls |
| Complex interactions | Simple call verification |
| Reused across many tests | One-off verifications |
| Want readable tests | Quick to write |

## Files

- `service.py` - Service with Protocol dependencies
- `fakes.py` - Fake implementations for testing
- `test_with_fakes.py` - Tests using fakes
- `test_with_mocks.py` - Tests using mocks
