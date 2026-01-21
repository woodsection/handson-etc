"""
Tests Using Fake Implementations

Demonstrates:
- Testing with fake dependencies
- Clean, readable test code
- No mock framework needed
"""

import pytest
from service import (
    NotificationService,
    UserRegistrationService,
    OrderService,
    User,
)
from fakes import (
    FakeEmailSender,
    FakeUserRepository,
    FakePaymentGateway,
    FakeLogger,
)


# ============================================================
# Fixtures
# ============================================================

@pytest.fixture
def email_sender():
    return FakeEmailSender()


@pytest.fixture
def user_repo():
    return FakeUserRepository()


@pytest.fixture
def payment_gateway():
    return FakePaymentGateway()


@pytest.fixture
def logger():
    return FakeLogger()


@pytest.fixture
def notification_service(email_sender, logger):
    return NotificationService(email_sender, logger)


@pytest.fixture
def registration_service(user_repo, email_sender, logger):
    return UserRegistrationService(user_repo, email_sender, logger)


@pytest.fixture
def order_service(user_repo, payment_gateway, email_sender, logger):
    return OrderService(user_repo, payment_gateway, email_sender, logger)


# ============================================================
# NotificationService Tests
# ============================================================

class TestNotificationService:
    
    def test_send_welcome_email_success(self, notification_service, email_sender, logger):
        """Should send welcome email to user"""
        user = User(id=1, email="alice@example.com", name="Alice")
        
        result = notification_service.send_welcome_email(user)
        
        assert result is True
        assert email_sender.email_count() == 1
        assert email_sender.was_email_sent_to("alice@example.com")
        
        email = email_sender.last_email()
        assert email.subject == "Welcome!"
        assert "Alice" in email.body
    
    def test_send_welcome_email_logs_success(self, notification_service, logger):
        """Should log successful email send"""
        user = User(id=1, email="bob@example.com", name="Bob")
        
        notification_service.send_welcome_email(user)
        
        assert logger.has_info("bob@example.com")
        assert len(logger.error_logs()) == 0
    
    def test_send_welcome_email_failure(self, logger):
        """Should handle email failure gracefully"""
        failing_sender = FakeEmailSender(should_fail=True)
        service = NotificationService(failing_sender, logger)
        user = User(id=1, email="test@example.com", name="Test")
        
        result = service.send_welcome_email(user)
        
        assert result is False
        assert logger.has_error("Failed to send")
    
    def test_send_password_reset(self, notification_service, email_sender):
        """Should send password reset with token"""
        user = User(id=1, email="user@example.com", name="User")
        
        notification_service.send_password_reset(user, "abc123")
        
        email = email_sender.last_email()
        assert "Password Reset" in email.subject
        assert "abc123" in email.body


# ============================================================
# UserRegistrationService Tests
# ============================================================

class TestUserRegistrationService:
    
    def test_register_new_user(self, registration_service, user_repo):
        """Should create new user"""
        user = registration_service.register("new@example.com", "New User")
        
        assert user.id is not None
        assert user.email == "new@example.com"
        assert user.name == "New User"
        assert user_repo.count() == 1
    
    def test_register_sends_welcome_email(self, registration_service, email_sender):
        """Should send welcome email after registration"""
        registration_service.register("welcome@example.com", "Welcome User")
        
        assert email_sender.email_count() == 1
        assert email_sender.was_email_sent_to("welcome@example.com")
    
    def test_register_duplicate_email_raises(self, registration_service, user_repo):
        """Should reject duplicate email"""
        # Pre-populate with existing user
        user_repo.add_user(User(id=1, email="existing@example.com", name="Existing"))
        
        with pytest.raises(ValueError) as exc_info:
            registration_service.register("existing@example.com", "Duplicate")
        
        assert "already registered" in str(exc_info.value)
    
    def test_register_logs_events(self, registration_service, logger):
        """Should log registration"""
        registration_service.register("logged@example.com", "Logged User")
        
        assert logger.has_info("registered")
        assert logger.has_info("logged@example.com")


# ============================================================
# OrderService Tests
# ============================================================

class TestOrderService:
    
    @pytest.fixture
    def active_user(self, user_repo):
        """Create an active user for order tests"""
        return user_repo.add_user(User(id=1, email="buyer@example.com", name="Buyer"))
    
    def test_place_order_success(self, order_service, payment_gateway, active_user):
        """Should process order successfully"""
        result = order_service.place_order(user_id=1, amount=99.99)
        
        assert result.success is True
        assert result.order_id is not None
        assert payment_gateway.charge_count() == 1
        assert payment_gateway.total_charged() == 99.99
    
    def test_place_order_sends_confirmation(self, order_service, email_sender, active_user):
        """Should send confirmation email"""
        order_service.place_order(user_id=1, amount=50.00)
        
        assert email_sender.email_count() == 1
        email = email_sender.last_email()
        assert "Confirmation" in email.subject
        assert "$50.0" in email.body
    
    def test_place_order_user_not_found(self, order_service, payment_gateway):
        """Should fail if user doesn't exist"""
        result = order_service.place_order(user_id=999, amount=100.00)
        
        assert result.success is False
        assert "not found" in result.error_message
        assert payment_gateway.charge_count() == 0  # No charge attempted
    
    def test_place_order_inactive_user(self, order_service, user_repo, payment_gateway):
        """Should reject inactive user"""
        user_repo.add_user(User(id=2, email="inactive@example.com", name="Inactive", is_active=False))
        
        result = order_service.place_order(user_id=2, amount=100.00)
        
        assert result.success is False
        assert "inactive" in result.error_message
        assert payment_gateway.charge_count() == 0
    
    def test_place_order_payment_failure(self, user_repo, email_sender, logger):
        """Should handle payment failure"""
        user_repo.add_user(User(id=1, email="test@example.com", name="Test"))
        failing_gateway = FakePaymentGateway(should_fail=True, failure_message="Card declined")
        
        service = OrderService(user_repo, failing_gateway, email_sender, logger)
        result = service.place_order(user_id=1, amount=100.00)
        
        assert result.success is False
        assert "Card declined" in result.error_message
        assert email_sender.email_count() == 0  # No confirmation sent
        assert logger.has_error("Payment failed")


# ============================================================
# Integration Style Tests
# ============================================================

class TestCompleteWorkflow:
    """Tests that exercise multiple services together"""
    
    def test_register_then_order(self, registration_service, order_service, email_sender):
        """User registers and places an order"""
        # Register
        user = registration_service.register("customer@example.com", "Customer")
        assert email_sender.email_count() == 1  # Welcome email
        
        # Place order
        result = order_service.place_order(user.id, 149.99)
        assert result.success is True
        assert email_sender.email_count() == 2  # + Confirmation email
        
        # Verify both emails sent to same address
        emails = email_sender.get_emails_to("customer@example.com")
        assert len(emails) == 2
        subjects = [e.subject for e in emails]
        assert "Welcome!" in subjects
        assert "Order Confirmation" in subjects
