"""
Context Propagation in OpenTelemetry

Demonstrates:
- Trace context injection/extraction
- Cross-service trace correlation
- W3C TraceContext format
"""

import sys
import time
from typing import Dict, Any

sys.path.insert(0, "../01-basics")
from config import setup_tracing, shutdown_tracing

from opentelemetry import trace, propagate
from opentelemetry.trace import SpanKind


def service_a(tracer: trace.Tracer) -> Dict[str, str]:
    """
    Service A: Creates initial request and propagates context
    Simulates an API gateway or frontend service
    """
    
    with tracer.start_as_current_span(
        "service-a.handle-request",
        kind=SpanKind.SERVER
    ) as span:
        span.set_attribute("service.name", "service-a")
        span.set_attribute("http.method", "POST")
        span.set_attribute("http.url", "/api/orders")
        
        print("Service A: Handling incoming request")
        span.add_event("request.received")
        
        # Do some work
        time.sleep(0.02)
        
        # Prepare to call Service B
        # Inject trace context into "headers" (simulated)
        headers: Dict[str, str] = {}
        propagate.inject(headers)
        
        print(f"Service A: Injected headers: {headers}")
        span.add_event("calling.service-b", {
            "propagated.headers": list(headers.keys())
        })
        
        # Simulate HTTP call to Service B
        # In real code, you'd make an actual HTTP request with these headers
        response = simulate_http_call_to_service_b(headers)
        
        span.set_attribute("http.status_code", 200)
        return response


def simulate_http_call_to_service_b(headers: Dict[str, str]) -> Dict[str, Any]:
    """
    Simulates network call to Service B
    In reality, this would be: requests.post(..., headers=headers)
    """
    # Create a new tracer for Service B (simulating different service)
    tracer_b = trace.get_tracer("service-b")
    return service_b(tracer_b, headers)


def service_b(tracer: trace.Tracer, incoming_headers: Dict[str, str]) -> Dict[str, Any]:
    """
    Service B: Receives request with propagated context
    Simulates a backend microservice
    """
    
    # Extract trace context from incoming headers
    # This connects Service B's spans to Service A's trace
    ctx = propagate.extract(incoming_headers)
    
    # Start span with extracted context
    with tracer.start_as_current_span(
        "service-b.process-order",
        context=ctx,
        kind=SpanKind.SERVER
    ) as span:
        span.set_attribute("service.name", "service-b")
        
        print("Service B: Processing order (trace continues from Service A)")
        span.add_event("order.processing.start")
        
        # Service B does its own work
        with tracer.start_as_current_span("validate-inventory") as child:
            child.set_attribute("inventory.check", True)
            time.sleep(0.03)
            child.add_event("inventory.available", {"quantity": 100})
        
        # Service B calls Service C
        headers_for_c: Dict[str, str] = {}
        propagate.inject(headers_for_c)
        
        print(f"Service B: Calling Service C with headers: {list(headers_for_c.keys())}")
        
        # Call Service C
        db_result = simulate_http_call_to_service_c(headers_for_c)
        
        span.add_event("order.processing.complete")
        return {"order_id": 12345, "db_result": db_result}


def simulate_http_call_to_service_c(headers: Dict[str, str]) -> Dict[str, Any]:
    """Simulates network call to Service C"""
    tracer_c = trace.get_tracer("service-c")
    return service_c(tracer_c, headers)


def service_c(tracer: trace.Tracer, incoming_headers: Dict[str, str]) -> Dict[str, Any]:
    """
    Service C: Database service
    Simulates the deepest service in the call chain
    """
    
    ctx = propagate.extract(incoming_headers)
    
    with tracer.start_as_current_span(
        "service-c.database-operation",
        context=ctx,
        kind=SpanKind.SERVER
    ) as span:
        span.set_attribute("service.name", "service-c")
        span.set_attribute("db.system", "postgresql")
        
        print("Service C: Database operation (trace continues from Service B)")
        
        with tracer.start_as_current_span(
            "db.insert",
            kind=SpanKind.CLIENT
        ) as db_span:
            db_span.set_attribute("db.statement", "INSERT INTO orders ...")
            time.sleep(0.02)
            db_span.add_event("insert.complete", {"rows": 1})
        
        return {"inserted": True, "id": 12345}


def demonstrate_manual_propagation():
    """
    Shows the full flow of context propagation across 3 services
    """
    print("=" * 60)
    print("Context Propagation Demo: 3-Service Chain")
    print("=" * 60)
    print()
    print("Flow: Service A -> Service B -> Service C")
    print()
    
    # Setup tracing for Service A (entry point)
    tracer_a = setup_tracing("service-a")
    
    # Start the request chain
    result = service_a(tracer_a)
    
    print()
    print(f"Final result: {result}")
    print()
    print("=" * 60)
    print("In Jaeger, you should see ONE trace spanning all 3 services!")
    print("Look for: service-a -> service-b -> service-c")
    print("=" * 60)


def demonstrate_w3c_format():
    """
    Shows the W3C TraceContext header format
    """
    tracer = trace.get_tracer("w3c-demo")
    
    print("\n" + "=" * 60)
    print("W3C TraceContext Format Demo")
    print("=" * 60)
    
    with tracer.start_as_current_span("parent-span") as span:
        # Get the current span's context
        ctx = span.get_span_context()
        
        print(f"\nSpan Context:")
        print(f"  Trace ID: {format(ctx.trace_id, '032x')}")
        print(f"  Span ID:  {format(ctx.span_id, '016x')}")
        print(f"  Trace Flags: {ctx.trace_flags}")
        
        # Inject into headers
        headers: Dict[str, str] = {}
        propagate.inject(headers)
        
        print(f"\nW3C Headers (what gets sent over HTTP):")
        for key, value in headers.items():
            print(f"  {key}: {value}")
        
        print("\nHeader format: traceparent = version-traceId-parentId-flags")
        print("  version: 00 (current)")
        print("  traceId: 32 hex chars")
        print("  parentId: 16 hex chars (current span's ID)")
        print("  flags: 01 = sampled")


def main():
    # Demo 1: Full propagation chain
    demonstrate_manual_propagation()
    
    # Demo 2: W3C format explanation
    demonstrate_w3c_format()
    
    print("\nView traces at http://localhost:16686")
    print("Services: service-a, service-b, service-c")
    
    shutdown_tracing()


if __name__ == "__main__":
    main()
