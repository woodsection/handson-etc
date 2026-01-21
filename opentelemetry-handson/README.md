# OpenTelemetry Hands-on Tutorial

Learn OpenTelemetry - the standard for observability (traces, metrics, logs).

## Prerequisites

- Docker & Docker Compose (for Jaeger)
- Python 3.11+

## What You'll Learn

1. **01-basics**: OpenTelemetry concepts, manual tracing
2. **02-tracing**: Spans, attributes, events, context propagation
3. **03-metrics**: Counters, gauges, histograms
4. **04-fastapi-integration**: Auto-instrumentation with FastAPI

## Quick Start

```bash
# Start Jaeger for trace visualization
docker compose up -d

# Install dependencies
pip install -r requirements.txt

# Run first example
cd 01-basics
python simple_trace.py

# View traces at http://localhost:16686
```

## Architecture

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────┐
│ Application │────▶│  OTel Collector  │────▶│   Jaeger    │
│  (Traces)   │     │   (Optional)     │     │   (UI)      │
└─────────────┘     └──────────────────┘     └─────────────┘
                            │
                            ▼
                    ┌─────────────┐
                    │ Prometheus  │
                    │  (Metrics)  │
                    └─────────────┘
```

For this tutorial, we send directly to Jaeger (simpler setup).

## Key Concepts

### Traces
A trace represents the full journey of a request through your system.
Made up of **spans**.

### Spans
A span represents a single operation. Has:
- Name
- Start/end time
- Attributes (key-value metadata)
- Events (timestamped logs)
- Status (OK, ERROR)

### Context
How trace information propagates across service boundaries.

## Project Structure

```
opentelemetry-handson/
├── docker-compose.yml    # Jaeger
├── requirements.txt
├── 01-basics/            # First traces
├── 02-tracing/           # Deep dive into tracing
├── 03-metrics/           # Metrics collection
└── 04-fastapi-integration/  # Real app instrumentation
```
