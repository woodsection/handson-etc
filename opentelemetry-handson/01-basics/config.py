"""Reusable OpenTelemetry configuration"""

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource, SERVICE_NAME


def setup_tracing(service_name: str = "my-service") -> trace.Tracer:
    """Configure OpenTelemetry tracing
    
    Args:
        service_name: Name that appears in Jaeger
        
    Returns:
        Configured tracer instance
    """
    # Resource identifies your service
    resource = Resource(attributes={
        SERVICE_NAME: service_name
    })
    
    # Create provider with resource
    provider = TracerProvider(resource=resource)
    
    # Export to Jaeger via OTLP
    exporter = OTLPSpanExporter(
        endpoint="localhost:4317",
        insecure=True
    )
    
    # Batch processor for efficiency
    processor = BatchSpanProcessor(exporter)
    provider.add_span_processor(processor)
    
    # Set as global provider
    trace.set_tracer_provider(provider)
    
    # Return a tracer
    return trace.get_tracer(service_name)


def shutdown_tracing():
    """Flush and shutdown tracing"""
    provider = trace.get_tracer_provider()
    if hasattr(provider, 'shutdown'):
        provider.shutdown()
