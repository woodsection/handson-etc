# Step 03: OpenTelemetry Metrics

## Goal
Learn to collect and export application metrics using OpenTelemetry.

## Prerequisites

```bash
cd ..
docker compose up -d
pip install -r requirements.txt
```

## Metric Types

### 1. Counter
Monotonically increasing value. Use for: requests, errors, items processed.

```python
counter = meter.create_counter("requests_total")
counter.add(1, {"method": "GET", "status": "200"})
```

### 2. UpDownCounter
Can increase or decrease. Use for: active connections, queue size.

```python
gauge = meter.create_up_down_counter("active_connections")
gauge.add(1)   # Connection opened
gauge.add(-1)  # Connection closed
```

### 3. Histogram
Distribution of values. Use for: latency, request sizes.

```python
histogram = meter.create_histogram("request_duration_ms")
histogram.record(45.2, {"endpoint": "/api/users"})
```

### 4. Observable Gauge (Async)
Sampled periodically. Use for: CPU usage, memory, temperature.

```python
def get_memory_usage(options):
    yield Observation(get_memory_mb(), {})

meter.create_observable_gauge("memory_usage_mb", [get_memory_usage])
```

## Run Examples

```bash
# Basic metric types
python basic_metrics.py

# Real-world application metrics
python app_metrics.py

# Observable/async metrics
python observable_metrics.py
```

## Files

- `metrics_config.py` - Reusable metrics configuration
- `basic_metrics.py` - Counter, UpDownCounter, Histogram examples
- `app_metrics.py` - Simulated application with realistic metrics
- `observable_metrics.py` - System metrics with callbacks

## Viewing Metrics

For this tutorial, metrics are printed to console.
In production, you'd export to Prometheus, Grafana, etc.

```bash
# With Prometheus (optional setup)
# Add prometheus-client to requirements
# Access at http://localhost:8000/metrics
```
