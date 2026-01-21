"""
Service to be tested

Dependencies are defined as Protocols, making them easy to fake/mock.
"""

from typing import Protocol, Optional, List
from dataclasses import dataclass


# ============================================================
# Protocols (Interfaces)
# ============================================================

class EmailSender(Protocol):
    def send(self, to: str, subject: str, body: str) -> bool: ...


class UserRepository(Protocol):
    def find_by_id(self, user_id: int) -> Optional["User"]: ...
    def find_by_email(self, email: str) -> Optional["User"]: ...
    def save(self, user: "User") -> "User": ...


class PaymentGateway(Protocol):
    def charge(self, user_id: int, amount: float) -> "PaymentResult": ...
    def refund(self, payment_id: str) -> bool: ...


class Logger(Protocol):
    def info(self, message: str) -> None: ...
    def error(self, message: str) -> None: ...


# ============================================================
# Domain Models
# ============================================================

@dataclass
class User:
    id: Optional[int]
    email: str
    name: str
    is_active: bool = True


@dataclass
class PaymentResult:
    success: bool
    payment_id: Optional[str] = None
    error_message: Optional[str] = None


@dataclass
class OrderResult:
    success: bool
    order_id: Optional[str] = None
    error_message: Optional[str] = None


# ============================================================
# Services
# ============================================================

class NotificationService:
    """Service for sending notifications"""
    
    def __init__(self, email_sender: EmailSender, logger: Logger):
        self.email_sender = email_sender
        self.logger = logger
    
    def send_welcome_email(self, user: User) -> bool:
        """Send welcome email to new user"""
        self.logger.info(f"Sending welcome email to {user.email}")
        
        success = self.email_sender.send(
            to=user.email,
            subject="Welcome!",
            body=f"Hello {user.name}, welcome to our platform!"
        )
        
        if success:
            self.logger.info(f"Welcome email sent to {user.email}")
        else:
            self.logger.error(f"Failed to send welcome email to {user.email}")
        
        return success
    
    def send_password_reset(self, user: User, reset_token: str) -> bool:
        """Send password reset email"""
        reset_url = f"https://example.com/reset?token={reset_token}"
        
        return self.email_sender.send(
            to=user.email,
            subject="Password Reset",
            body=f"Click here to reset your password: {reset_url}"
        )


class UserRegistrationService:
    """Service for user registration"""
    
    def __init__(
        self,
        user_repo: UserRepository,
        email_sender: EmailSender,
        logger: Logger
    ):
        self.user_repo = user_repo
        self.email_sender = email_sender
        self.logger = logger
    
    def register(self, email: str, name: str) -> User:
        """Register a new user"""
        
        # Check if email already exists
        existing = self.user_repo.find_by_email(email)
        if existing:
            self.logger.error(f"Registration failed: {email} already exists")
            raise ValueError(f"Email {email} already registered")
        
        # Create user
        user = User(id=None, email=email, name=name)
        saved_user = self.user_repo.save(user)
        
        self.logger.info(f"User registered: {saved_user.email}")
        
        # Send welcome email
        self.email_sender.send(
            to=saved_user.email,
            subject="Welcome!",
            body=f"Hello {saved_user.name}, thanks for joining!"
        )
        
        return saved_user


class OrderService:
    """Service for processing orders"""
    
    def __init__(
        self,
        user_repo: UserRepository,
        payment_gateway: PaymentGateway,
        email_sender: EmailSender,
        logger: Logger
    ):
        self.user_repo = user_repo
        self.payment_gateway = payment_gateway
        self.email_sender = email_sender
        self.logger = logger
    
    def place_order(self, user_id: int, amount: float) -> OrderResult:
        """Place an order for a user"""
        
        # Get user
        user = self.user_repo.find_by_id(user_id)
        if not user:
            return OrderResult(
                success=False,
                error_message="User not found"
            )
        
        if not user.is_active:
            return OrderResult(
                success=False,
                error_message="User account is inactive"
            )
        
        # Process payment
        self.logger.info(f"Processing payment of ${amount} for user {user_id}")
        payment = self.payment_gateway.charge(user_id, amount)
        
        if not payment.success:
            self.logger.error(f"Payment failed: {payment.error_message}")
            return OrderResult(
                success=False,
                error_message=f"Payment failed: {payment.error_message}"
            )
        
        # Send confirmation email
        self.email_sender.send(
            to=user.email,
            subject="Order Confirmation",
            body=f"Your order of ${amount} has been placed. Payment ID: {payment.payment_id}"
        )
        
        self.logger.info(f"Order placed for user {user_id}, payment {payment.payment_id}")
        
        return OrderResult(
            success=True,
            order_id=f"ORD-{payment.payment_id}"
        )
