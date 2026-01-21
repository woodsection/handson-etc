"""
Span Attributes and Events

Demonstrates:
- Setting various attribute types
- Semantic conventions
- Adding timestamped events
"""

import sys
import time

sys.path.insert(0, "..")
from opentelemetry import trace
from opentelemetry.trace import SpanKind

# Import config from parent directory
sys.path.insert(0, "../01-basics")
from config import setup_tracing, shutdown_tracing


def simulate_http_request(tracer: trace.Tracer):
    """Simulate an HTTP request with proper attributes"""
    
    # SpanKind.SERVER for incoming requests
    with tracer.start_as_current_span(
        "HTTP GET /api/users",
        kind=SpanKind.SERVER
    ) as span:
        # HTTP semantic conventions
        # See: https://opentelemetry.io/docs/specs/semconv/http/
        span.set_attribute("http.method", "GET")
        span.set_attribute("http.url", "https://api.example.com/api/users")
        span.set_attribute("http.target", "/api/users")
        span.set_attribute("http.host", "api.example.com")
        span.set_attribute("http.scheme", "https")
        span.set_attribute("http.user_agent", "Mozilla/5.0")
        span.set_attribute("http.request_content_length", 0)
        
        # Add event: request received
        span.add_event("request.received", {
            "client.ip": "192.168.1.100",
            "request.id": "req-abc-123"
        })
        
        time.sleep(0.05)
        
        # Simulate auth check
        with tracer.start_as_current_span("auth.check") as auth_span:
            auth_span.set_attribute("auth.method", "jwt")
            auth_span.set_attribute("auth.user_id", "user-456")
            
            # Event: auth result
            span.add_event("auth.completed", {
                "auth.success": True,
                "auth.roles": "admin,user"
            })
            time.sleep(0.02)
        
        # Simulate database query
        with tracer.start_as_current_span(
            "db.query",
            kind=SpanKind.CLIENT
        ) as db_span:
            # Database semantic conventions
            db_span.set_attribute("db.system", "postgresql")
            db_span.set_attribute("db.name", "myapp")
            db_span.set_attribute("db.user", "app_user")
            db_span.set_attribute("db.statement", "SELECT * FROM users LIMIT 10")
            db_span.set_attribute("db.operation", "SELECT")
            db_span.set_attribute("db.sql.table", "users")
            
            # Event: query execution
            db_span.add_event("query.start")
            time.sleep(0.03)
            db_span.add_event("query.complete", {
                "db.rows_returned": 10,
                "db.duration_ms": 30
            })
        
        # Response attributes
        span.set_attribute("http.status_code", 200)
        span.set_attribute("http.response_content_length", 1024)
        
        # Event: response sent
        span.add_event("response.sent", {
            "response.size_bytes": 1024,
            "response.items_count": 10
        })


def simulate_external_call(tracer: trace.Tracer):
    """Simulate calling an external service"""
    
    # SpanKind.CLIENT for outgoing requests
    with tracer.start_as_current_span(
        "HTTP POST external-api",
        kind=SpanKind.CLIENT
    ) as span:
        span.set_attribute("http.method", "POST")
        span.set_attribute("http.url", "https://external.api/webhook")
        span.set_attribute("peer.service", "payment-gateway")
        
        # Event: before sending
        span.add_event("request.sending", {
            "payload.size_bytes": 256
        })
        
        time.sleep(0.1)
        
        # Event: response received
        span.add_event("response.received", {
            "http.status_code": 202,
            "response.size_bytes": 64
        })
        
        span.set_attribute("http.status_code", 202)


def demonstrate_attribute_types(tracer: trace.Tracer):
    """Show different attribute value types"""
    
    with tracer.start_as_current_span("attribute-types") as span:
        # String
        span.set_attribute("string.value", "hello world")
        
        # Integer
        span.set_attribute("int.value", 42)
        
        # Float
        span.set_attribute("float.value", 3.14159)
        
        # Boolean
        span.set_attribute("bool.value", True)
        
        # Arrays (homogeneous only)
        span.set_attribute("string.array", ["a", "b", "c"])
        span.set_attribute("int.array", [1, 2, 3])
        span.set_attribute("float.array", [1.1, 2.2, 3.3])
        span.set_attribute("bool.array", [True, False, True])
        
        # Events with attributes
        span.add_event("demo.event", {
            "event.string": "value",
            "event.int": 123,
            "event.float": 1.5,
            "event.bool": False
        })


def main():
    tracer = setup_tracing("tracing-deep-dive")
    
    with tracer.start_as_current_span("demo-session") as root:
        root.set_attribute("demo.name", "attributes-and-events")
        
        print("1. Simulating HTTP request with full attributes...")
        simulate_http_request(tracer)
        
        print("2. Simulating external API call...")
        simulate_external_call(tracer)
        
        print("3. Demonstrating attribute types...")
        demonstrate_attribute_types(tracer)
    
    print("\nDone! View traces at http://localhost:16686")
    print("Service: tracing-deep-dive")
    
    shutdown_tracing()


if __name__ == "__main__":
    main()
