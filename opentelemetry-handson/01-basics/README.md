# Step 01: OpenTelemetry Basics

## Goal
Create your first trace and view it in Jaeger.

## Prerequisites

```bash
# From opentelemetry-handson directory
cd ..
docker compose up -d  # Start Jaeger
pip install -r requirements.txt
```

## Run the Example

```bash
python simple_trace.py
```

Then open http://localhost:16686 and:
1. Select "my-service" from the Service dropdown
2. Click "Find Traces"
3. Click on a trace to see details

## Key Concepts

### 1. TracerProvider
Global configuration for tracing - where to send traces, how to process them.

```python
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

provider = TracerProvider()
provider.add_span_processor(BatchSpanProcessor(exporter))
trace.set_tracer_provider(provider)
```

### 2. Tracer
Creates spans. Get one from the provider.

```python
tracer = trace.get_tracer("my-service")
```

### 3. Span
A single operation in your trace.

```python
with tracer.start_as_current_span("operation-name") as span:
    # Your code here
    span.set_attribute("key", "value")
```

## Files

- `simple_trace.py` - First trace example
- `config.py` - Reusable tracer configuration
