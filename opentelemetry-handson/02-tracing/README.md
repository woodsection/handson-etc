# Step 02: Deep Dive into Tracing

## Goal
Master spans, attributes, events, status, and context propagation.

## Prerequisites

```bash
cd ..
docker compose up -d
pip install -r requirements.txt
```

## Topics Covered

### 1. Span Attributes
Key-value pairs that describe the span.

```python
span.set_attribute("http.method", "GET")
span.set_attribute("http.status_code", 200)
span.set_attribute("user.id", 12345)
```

### 2. Span Events
Timestamped logs attached to a span.

```python
span.add_event("cache-miss", {"key": "user:123"})
span.add_event("retry-attempt", {"attempt": 2, "reason": "timeout"})
```

### 3. Span Status
Indicate success or failure.

```python
from opentelemetry.trace import StatusCode

span.set_status(StatusCode.OK)
span.set_status(StatusCode.ERROR, "Connection refused")
```

### 4. Exception Recording
Automatically capture exceptions.

```python
try:
    risky_operation()
except Exception as e:
    span.record_exception(e)
    span.set_status(StatusCode.ERROR, str(e))
    raise
```

### 5. Context Propagation
Pass trace context across service boundaries.

```python
from opentelemetry import propagate

# Inject into headers (outgoing request)
headers = {}
propagate.inject(headers)

# Extract from headers (incoming request)
context = propagate.extract(headers)
with tracer.start_as_current_span("operation", context=context):
    ...
```

## Run Examples

```bash
# Basic attributes and events
python attributes_events.py

# Error handling and status
python error_handling.py

# Context propagation simulation
python context_propagation.py
```

## Files

- `attributes_events.py` - Comprehensive attribute and event examples
- `error_handling.py` - Exception recording and status codes
- `context_propagation.py` - Cross-service trace propagation
