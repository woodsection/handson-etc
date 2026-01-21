"""
Fake Implementations for Testing

These are working implementations that store state in memory.
Useful for integration-style tests without external dependencies.
"""

from typing import Optional, List
from dataclasses import dataclass, field
from service import User, PaymentResult


# ============================================================
# Fake Email Sender
# ============================================================

@dataclass
class SentEmail:
    to: str
    subject: str
    body: str


class FakeEmailSender:
    """
    Fake email sender that stores sent emails.
    
    Allows tests to verify:
    - What emails were sent
    - How many emails were sent
    - Email content
    """
    
    def __init__(self, should_fail: bool = False):
        self.sent_emails: List[SentEmail] = []
        self.should_fail = should_fail
    
    def send(self, to: str, subject: str, body: str) -> bool:
        if self.should_fail:
            return False
        
        self.sent_emails.append(SentEmail(to=to, subject=subject, body=body))
        return True
    
    # Test helper methods
    
    def email_count(self) -> int:
        return len(self.sent_emails)
    
    def was_email_sent_to(self, email: str) -> bool:
        return any(e.to == email for e in self.sent_emails)
    
    def get_emails_to(self, email: str) -> List[SentEmail]:
        return [e for e in self.sent_emails if e.to == email]
    
    def last_email(self) -> Optional[SentEmail]:
        return self.sent_emails[-1] if self.sent_emails else None
    
    def reset(self) -> None:
        self.sent_emails.clear()


# ============================================================
# Fake User Repository
# ============================================================

class FakeUserRepository:
    """
    Fake user repository using in-memory storage.
    
    Provides a working repository without database.
    """
    
    def __init__(self):
        self._users: dict[int, User] = {}
        self._email_index: dict[str, int] = {}
        self._next_id = 1
    
    def find_by_id(self, user_id: int) -> Optional[User]:
        return self._users.get(user_id)
    
    def find_by_email(self, email: str) -> Optional[User]:
        user_id = self._email_index.get(email)
        return self._users.get(user_id) if user_id else None
    
    def save(self, user: User) -> User:
        if user.id is None:
            user.id = self._next_id
            self._next_id += 1
        
        self._users[user.id] = user
        self._email_index[user.email] = user.id
        return user
    
    # Test helper methods
    
    def add_user(self, user: User) -> User:
        """Helper to pre-populate repository with test data"""
        return self.save(user)
    
    def count(self) -> int:
        return len(self._users)
    
    def reset(self) -> None:
        self._users.clear()
        self._email_index.clear()
        self._next_id = 1


# ============================================================
# Fake Payment Gateway
# ============================================================

class FakePaymentGateway:
    """
    Fake payment gateway for testing.
    
    Can be configured to succeed or fail.
    """
    
    def __init__(self, should_fail: bool = False, failure_message: str = "Payment declined"):
        self.should_fail = should_fail
        self.failure_message = failure_message
        self.charges: List[dict] = []
        self.refunds: List[str] = []
        self._next_payment_id = 1
    
    def charge(self, user_id: int, amount: float) -> PaymentResult:
        if self.should_fail:
            return PaymentResult(
                success=False,
                error_message=self.failure_message
            )
        
        payment_id = f"PAY-{self._next_payment_id}"
        self._next_payment_id += 1
        
        self.charges.append({
            "user_id": user_id,
            "amount": amount,
            "payment_id": payment_id
        })
        
        return PaymentResult(success=True, payment_id=payment_id)
    
    def refund(self, payment_id: str) -> bool:
        self.refunds.append(payment_id)
        return True
    
    # Test helper methods
    
    def total_charged(self) -> float:
        return sum(c["amount"] for c in self.charges)
    
    def charge_count(self) -> int:
        return len(self.charges)
    
    def was_charged(self, user_id: int) -> bool:
        return any(c["user_id"] == user_id for c in self.charges)
    
    def reset(self) -> None:
        self.charges.clear()
        self.refunds.clear()
        self._next_payment_id = 1


# ============================================================
# Fake Logger
# ============================================================

@dataclass
class LogEntry:
    level: str
    message: str


class FakeLogger:
    """
    Fake logger that stores log entries.
    
    Useful for verifying that expected logs were produced.
    """
    
    def __init__(self):
        self.logs: List[LogEntry] = []
    
    def info(self, message: str) -> None:
        self.logs.append(LogEntry(level="INFO", message=message))
    
    def error(self, message: str) -> None:
        self.logs.append(LogEntry(level="ERROR", message=message))
    
    # Test helper methods
    
    def info_logs(self) -> List[str]:
        return [log.message for log in self.logs if log.level == "INFO"]
    
    def error_logs(self) -> List[str]:
        return [log.message for log in self.logs if log.level == "ERROR"]
    
    def has_info(self, substring: str) -> bool:
        return any(substring in log for log in self.info_logs())
    
    def has_error(self, substring: str) -> bool:
        return any(substring in log for log in self.error_logs())
    
    def reset(self) -> None:
        self.logs.clear()
