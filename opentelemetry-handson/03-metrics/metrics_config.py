"""Reusable OpenTelemetry Metrics Configuration"""

from opentelemetry import metrics
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import (
    ConsoleMetricExporter,
    PeriodicExportingMetricReader,
)
from opentelemetry.sdk.resources import Resource, SERVICE_NAME


def setup_metrics(service_name: str = "my-service", export_interval_ms: int = 5000):
    """Configure OpenTelemetry metrics
    
    Args:
        service_name: Name that identifies your service
        export_interval_ms: How often to export metrics (default 5s)
        
    Returns:
        Configured meter instance
    """
    # Resource identifies your service
    resource = Resource(attributes={
        SERVICE_NAME: service_name
    })
    
    # Console exporter for demo (prints metrics)
    # In production, use PrometheusExporter or OTLPMetricExporter
    exporter = ConsoleMetricExporter()
    
    # Reader collects and exports metrics periodically
    reader = PeriodicExportingMetricReader(
        exporter,
        export_interval_millis=export_interval_ms
    )
    
    # Create provider with resource and reader
    provider = MeterProvider(
        resource=resource,
        metric_readers=[reader]
    )
    
    # Set as global provider
    metrics.set_meter_provider(provider)
    
    # Return a meter
    return metrics.get_meter(service_name)


def shutdown_metrics():
    """Flush and shutdown metrics"""
    provider = metrics.get_meter_provider()
    if hasattr(provider, 'shutdown'):
        provider.shutdown()
