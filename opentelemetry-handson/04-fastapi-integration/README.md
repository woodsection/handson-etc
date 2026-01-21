# Step 04: FastAPI Integration

## Goal
Instrument a FastAPI application with automatic tracing.

## Run the Example

```bash
# Terminal 1: Start Jaeger
cd ..
docker compose up -d

# Terminal 2: Run the app
uvicorn app:app --reload

# Terminal 3: Make requests
curl http://localhost:8000/
curl http://localhost:8000/users/123
curl http://localhost:8000/slow
```

View traces at http://localhost:16686

## Auto-Instrumentation

OpenTelemetry can automatically trace:
- Incoming HTTP requests
- Outgoing HTTP requests (httpx, requests)
- Database queries (SQLAlchemy)
- Redis operations

```python
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

# Automatically trace all requests
FastAPIInstrumentor.instrument_app(app)
```

## Files

- `app.py` - FastAPI application with OTel
