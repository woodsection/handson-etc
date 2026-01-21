"""
Error Handling in OpenTelemetry

Demonstrates:
- Setting span status
- Recording exceptions
- Error propagation patterns
"""

import sys
import time
import random

sys.path.insert(0, "../01-basics")
from config import setup_tracing, shutdown_tracing

from opentelemetry import trace
from opentelemetry.trace import StatusCode


class DatabaseError(Exception):
    """Custom database error"""
    pass


class ValidationError(Exception):
    """Custom validation error"""
    pass


def risky_database_operation(tracer: trace.Tracer, should_fail: bool = False):
    """Simulate a database operation that might fail"""
    
    with tracer.start_as_current_span("db.insert") as span:
        span.set_attribute("db.system", "postgresql")
        span.set_attribute("db.operation", "INSERT")
        span.set_attribute("db.table", "orders")
        
        try:
            span.add_event("operation.start")
            time.sleep(0.05)
            
            if should_fail:
                raise DatabaseError("Connection pool exhausted")
            
            span.add_event("operation.success", {"rows_affected": 1})
            span.set_status(StatusCode.OK)
            return {"id": 123, "status": "created"}
            
        except DatabaseError as e:
            # Record the exception with full stack trace
            span.record_exception(e)
            span.set_status(StatusCode.ERROR, str(e))
            span.add_event("operation.failed", {
                "error.type": type(e).__name__,
                "error.message": str(e)
            })
            raise


def validate_input(tracer: trace.Tracer, data: dict):
    """Validate input data"""
    
    with tracer.start_as_current_span("validate.input") as span:
        span.set_attribute("validation.fields", list(data.keys()))
        
        errors = []
        
        if "email" not in data:
            errors.append("email is required")
        elif "@" not in data.get("email", ""):
            errors.append("email is invalid")
        
        if "amount" in data and data["amount"] < 0:
            errors.append("amount must be positive")
        
        if errors:
            span.set_attribute("validation.errors", errors)
            span.set_status(StatusCode.ERROR, "Validation failed")
            raise ValidationError(f"Validation errors: {', '.join(errors)}")
        
        span.set_status(StatusCode.OK)
        span.add_event("validation.passed")


def process_order(tracer: trace.Tracer, order_data: dict, simulate_failure: bool = False):
    """Process an order with proper error handling"""
    
    with tracer.start_as_current_span("process.order") as span:
        span.set_attribute("order.customer_id", order_data.get("customer_id"))
        
        try:
            # Step 1: Validate
            validate_input(tracer, order_data)
            
            # Step 2: Database operation
            result = risky_database_operation(tracer, should_fail=simulate_failure)
            
            # Step 3: Success
            span.set_attribute("order.id", result["id"])
            span.set_status(StatusCode.OK)
            span.add_event("order.completed", {"order_id": result["id"]})
            
            return result
            
        except ValidationError as e:
            # Validation errors are expected, log but don't re-record
            span.set_status(StatusCode.ERROR, "Validation failed")
            raise
            
        except DatabaseError as e:
            # Database errors - already recorded in child span
            span.set_status(StatusCode.ERROR, "Database operation failed")
            raise
            
        except Exception as e:
            # Unexpected errors - record here
            span.record_exception(e)
            span.set_status(StatusCode.ERROR, f"Unexpected: {e}")
            raise


def retry_with_backoff(tracer: trace.Tracer, operation_name: str, max_retries: int = 3):
    """Demonstrate retry pattern with tracing"""
    
    with tracer.start_as_current_span(f"retry.{operation_name}") as span:
        span.set_attribute("retry.max_attempts", max_retries)
        
        last_error = None
        
        for attempt in range(1, max_retries + 1):
            with tracer.start_as_current_span(f"attempt.{attempt}") as attempt_span:
                attempt_span.set_attribute("retry.attempt", attempt)
                
                try:
                    # Simulate operation that fails first 2 times
                    if attempt < 3:
                        raise ConnectionError(f"Connection failed (attempt {attempt})")
                    
                    attempt_span.set_status(StatusCode.OK)
                    span.set_attribute("retry.successful_attempt", attempt)
                    span.set_status(StatusCode.OK)
                    return f"Success on attempt {attempt}"
                    
                except Exception as e:
                    last_error = e
                    attempt_span.record_exception(e)
                    attempt_span.set_status(StatusCode.ERROR, str(e))
                    
                    # Add retry event
                    span.add_event("retry.scheduled", {
                        "attempt": attempt,
                        "error": str(e),
                        "backoff_ms": 100 * (2 ** attempt)
                    })
                    
                    time.sleep(0.01 * (2 ** attempt))  # Exponential backoff
        
        # All retries failed
        span.set_attribute("retry.exhausted", True)
        span.set_status(StatusCode.ERROR, f"All {max_retries} attempts failed")
        raise last_error


def main():
    tracer = setup_tracing("error-handling-demo")
    
    print("1. Successful order processing...")
    with tracer.start_as_current_span("demo.success"):
        try:
            result = process_order(tracer, {
                "customer_id": "cust-123",
                "email": "user@example.com",
                "amount": 99.99
            })
            print(f"   Success: {result}")
        except Exception as e:
            print(f"   Error: {e}")
    
    print("\n2. Validation failure...")
    with tracer.start_as_current_span("demo.validation-error"):
        try:
            process_order(tracer, {
                "customer_id": "cust-456",
                "amount": -10  # Invalid!
            })
        except ValidationError as e:
            print(f"   Expected error: {e}")
    
    print("\n3. Database failure...")
    with tracer.start_as_current_span("demo.database-error"):
        try:
            process_order(tracer, {
                "customer_id": "cust-789",
                "email": "test@test.com",
                "amount": 50
            }, simulate_failure=True)
        except DatabaseError as e:
            print(f"   Expected error: {e}")
    
    print("\n4. Retry pattern with eventual success...")
    with tracer.start_as_current_span("demo.retry"):
        try:
            result = retry_with_backoff(tracer, "external-call")
            print(f"   {result}")
        except Exception as e:
            print(f"   All retries failed: {e}")
    
    print("\nDone! View traces at http://localhost:16686")
    print("Service: error-handling-demo")
    print("\nLook for red/error spans and recorded exceptions.")
    
    shutdown_tracing()


if __name__ == "__main__":
    main()
