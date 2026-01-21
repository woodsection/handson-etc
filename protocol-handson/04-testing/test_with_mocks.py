"""
Tests Using unittest.mock

Demonstrates:
- Using Mock objects with Protocol-based dependencies
- Verifying method calls
- When mocks are preferred over fakes
"""

import pytest
from unittest.mock import Mock, MagicMock, call, patch
from service import (
    NotificationService,
    UserRegistrationService,
    OrderService,
    User,
    PaymentResult,
)


# ============================================================
# Basic Mock Usage
# ============================================================

class TestWithBasicMocks:
    """Basic mock patterns"""
    
    def test_notification_service_with_mock(self):
        """Use Mock objects for dependencies"""
        # Create mocks
        email_sender = Mock()
        email_sender.send.return_value = True
        
        logger = Mock()
        
        # Create service with mocked dependencies
        service = NotificationService(email_sender, logger)
        user = User(id=1, email="test@example.com", name="Test")
        
        # Call method
        result = service.send_welcome_email(user)
        
        # Assert result
        assert result is True
        
        # Verify mock calls
        email_sender.send.assert_called_once_with(
            to="test@example.com",
            subject="Welcome!",
            body="Hello Test, welcome to our platform!"
        )
        
        # Verify logger was called
        assert logger.info.call_count == 2
    
    def test_verify_call_arguments(self):
        """Verify specific arguments were passed"""
        email_sender = Mock()
        email_sender.send.return_value = True
        logger = Mock()
        
        service = NotificationService(email_sender, logger)
        user = User(id=1, email="alice@example.com", name="Alice")
        
        service.send_password_reset(user, "token123")
        
        # Get the actual call arguments
        call_args = email_sender.send.call_args
        
        # Verify named arguments
        assert call_args.kwargs["to"] == "alice@example.com"
        assert "token123" in call_args.kwargs["body"]
        assert call_args.kwargs["subject"] == "Password Reset"


# ============================================================
# Mock Return Values and Side Effects
# ============================================================

class TestMockReturnValues:
    """Configure mock behavior"""
    
    def test_configure_return_value(self):
        """Configure what mock returns"""
        user_repo = Mock()
        user_repo.find_by_email.return_value = None  # No existing user
        user_repo.save.return_value = User(id=42, email="new@example.com", name="New")
        
        email_sender = Mock()
        email_sender.send.return_value = True
        logger = Mock()
        
        service = UserRegistrationService(user_repo, email_sender, logger)
        result = service.register("new@example.com", "New")
        
        assert result.id == 42
    
    def test_mock_raising_exception(self):
        """Configure mock to raise exception"""
        payment_gateway = Mock()
        payment_gateway.charge.side_effect = Exception("Network error")
        
        user_repo = Mock()
        user_repo.find_by_id.return_value = User(id=1, email="test@example.com", name="Test")
        
        email_sender = Mock()
        logger = Mock()
        
        service = OrderService(user_repo, payment_gateway, email_sender, logger)
        
        with pytest.raises(Exception) as exc_info:
            service.place_order(1, 100.00)
        
        assert "Network error" in str(exc_info.value)
    
    def test_different_returns_on_each_call(self):
        """Return different values on successive calls"""
        user_repo = Mock()
        # First call returns None, second returns User
        user_repo.find_by_email.side_effect = [
            None,
            User(id=1, email="test@example.com", name="Test")
        ]
        
        # First call - no user found
        assert user_repo.find_by_email("test@example.com") is None
        
        # Second call - user found
        user = user_repo.find_by_email("test@example.com")
        assert user is not None
        assert user.id == 1


# ============================================================
# Verifying Call Order and Count
# ============================================================

class TestMockCallVerification:
    """Verify how mocks were called"""
    
    def test_verify_call_count(self):
        """Check how many times mock was called"""
        logger = Mock()
        email_sender = Mock()
        email_sender.send.return_value = True
        
        service = NotificationService(email_sender, logger)
        user = User(id=1, email="test@example.com", name="Test")
        
        service.send_welcome_email(user)
        service.send_password_reset(user, "token")
        
        assert email_sender.send.call_count == 2
        assert logger.info.call_count == 2  # One for welcome, none for reset
    
    def test_verify_calls_in_order(self):
        """Verify calls happened in expected order"""
        user_repo = Mock()
        user_repo.find_by_id.return_value = User(id=1, email="test@example.com", name="Test", is_active=True)
        
        payment_gateway = Mock()
        payment_gateway.charge.return_value = PaymentResult(success=True, payment_id="PAY-1")
        
        email_sender = Mock()
        email_sender.send.return_value = True
        
        logger = Mock()
        
        service = OrderService(user_repo, payment_gateway, email_sender, logger)
        service.place_order(1, 100.00)
        
        # Verify order of operations
        expected_calls = [
            call.info("Processing payment of $100.0 for user 1"),
            call.info("Order placed for user 1, payment PAY-1"),
        ]
        logger.info.assert_has_calls(expected_calls, any_order=False)
    
    def test_verify_no_calls(self):
        """Verify mock was never called"""
        user_repo = Mock()
        user_repo.find_by_id.return_value = None  # User not found
        
        payment_gateway = Mock()
        email_sender = Mock()
        logger = Mock()
        
        service = OrderService(user_repo, payment_gateway, email_sender, logger)
        service.place_order(999, 100.00)
        
        # Payment should not be attempted for missing user
        payment_gateway.charge.assert_not_called()
        email_sender.send.assert_not_called()


# ============================================================
# Spec and Auto-Spec
# ============================================================

class TestMockSpecs:
    """Using specs to catch typos and wrong method calls"""
    
    def test_mock_with_spec(self):
        """
        Spec ensures mock only has methods the real class has.
        Catches typos in test code.
        """
        from fakes import FakeEmailSender
        
        # Mock with spec - only allows methods FakeEmailSender has
        email_sender = Mock(spec=FakeEmailSender)
        email_sender.send.return_value = True
        
        # This works
        email_sender.send("to", "subject", "body")
        
        # This would raise AttributeError:
        # email_sender.sennd("to", "subject", "body")  # Typo!
    
    def test_auto_spec(self):
        """
        create_autospec checks argument signatures too.
        Even stricter than spec.
        """
        from unittest.mock import create_autospec
        from fakes import FakeEmailSender
        
        email_sender = create_autospec(FakeEmailSender)
        email_sender.send.return_value = True
        
        # This would raise TypeError due to wrong number of args:
        # email_sender.send("to")  # Missing arguments!
        
        # Correct usage
        email_sender.send("to", "subject", "body")


# ============================================================
# When to Use Mocks vs Fakes
# ============================================================

class TestMocksVsFakes:
    """
    Comparison of approaches:
    
    USE MOCKS WHEN:
    - Simple call verification is enough
    - Testing that methods were called with right args
    - Don't need working implementation
    - Quick one-off tests
    
    USE FAKES WHEN:
    - Need working behavior
    - Testing complex interactions
    - Same fake reused across many tests
    - Want more readable test assertions
    """
    
    def test_mock_approach_simple_verification(self):
        """Mock: Good for simple call verification"""
        email = Mock()
        email.send.return_value = True
        
        # ... use email ...
        email.send("to", "subject", "body")
        
        email.send.assert_called_once()
    
    def test_fake_approach_state_verification(self):
        """Fake: Good for verifying state/behavior"""
        from fakes import FakeEmailSender
        
        email = FakeEmailSender()
        
        # ... use email ...
        email.send("alice@example.com", "Hi", "Hello!")
        email.send("bob@example.com", "Hi", "Hello!")
        
        # More readable assertions
        assert email.email_count() == 2
        assert email.was_email_sent_to("alice@example.com")
        assert not email.was_email_sent_to("charlie@example.com")
