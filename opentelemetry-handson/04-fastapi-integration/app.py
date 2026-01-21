"""
FastAPI with OpenTelemetry Auto-Instrumentation

Run: uvicorn app:app --reload
View traces: http://localhost:16686
"""

import time
from fastapi import FastAPI, HTTPException
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource, SERVICE_NAME
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

# Setup tracing
resource = Resource(attributes={SERVICE_NAME: "fastapi-demo"})
provider = TracerProvider(resource=resource)
provider.add_span_processor(
    BatchSpanProcessor(OTLPSpanExporter(endpoint="localhost:4317", insecure=True))
)
trace.set_tracer_provider(provider)

tracer = trace.get_tracer(__name__)

# Create FastAPI app
app = FastAPI(title="OpenTelemetry Demo")

# Auto-instrument FastAPI
FastAPIInstrumentor.instrument_app(app)


@app.get("/")
async def root():
    """Simple endpoint - auto-traced"""
    return {"message": "Hello, OpenTelemetry!"}


@app.get("/users/{user_id}")
async def get_user(user_id: int):
    """User endpoint with custom spans"""
    with tracer.start_as_current_span("fetch_user_from_db") as span:
        span.set_attribute("user.id", user_id)
        # Simulate DB lookup
        time.sleep(0.05)
        
        if user_id == 0:
            span.set_attribute("error", True)
            raise HTTPException(status_code=404, detail="User not found")
        
        return {"user_id": user_id, "name": f"User {user_id}"}


@app.get("/slow")
async def slow_endpoint():
    """Endpoint with multiple operations"""
    with tracer.start_as_current_span("slow_operation"):
        with tracer.start_as_current_span("step1_fetch"):
            time.sleep(0.1)
        
        with tracer.start_as_current_span("step2_process"):
            time.sleep(0.2)
        
        with tracer.start_as_current_span("step3_save"):
            time.sleep(0.1)
    
    return {"status": "completed"}


@app.get("/error")
async def error_endpoint():
    """Endpoint that raises an error"""
    with tracer.start_as_current_span("risky_operation") as span:
        span.add_event("About to fail")
        span.set_status(trace.StatusCode.ERROR, "Intentional error")
        raise HTTPException(status_code=500, detail="Intentional error")
