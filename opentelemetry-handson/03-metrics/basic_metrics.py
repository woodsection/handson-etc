"""
Basic OpenTelemetry Metrics

Demonstrates:
- Counter (always increases)
- UpDownCounter (can increase/decrease)
- Histogram (distribution of values)
"""

import time
import random
from metrics_config import setup_metrics, shutdown_metrics


def demonstrate_counter(meter):
    """Counter: Monotonically increasing value"""
    
    print("\n" + "=" * 50)
    print("COUNTER DEMO")
    print("=" * 50)
    print("Counters only go UP. Perfect for:")
    print("  - Total requests")
    print("  - Errors encountered")
    print("  - Items processed")
    print()
    
    # Create a counter
    request_counter = meter.create_counter(
        name="http_requests_total",
        description="Total HTTP requests",
        unit="requests"
    )
    
    # Simulate requests
    endpoints = ["/api/users", "/api/products", "/api/orders"]
    methods = ["GET", "POST", "PUT"]
    statuses = ["200", "201", "400", "404", "500"]
    
    print("Simulating HTTP requests...")
    for i in range(20):
        endpoint = random.choice(endpoints)
        method = random.choice(methods)
        status = random.choice(statuses)
        
        # Add to counter with labels/attributes
        request_counter.add(1, {
            "endpoint": endpoint,
            "method": method,
            "status": status
        })
        
        print(f"  {method} {endpoint} -> {status}")
        time.sleep(0.1)


def demonstrate_updown_counter(meter):
    """UpDownCounter: Can increase AND decrease"""
    
    print("\n" + "=" * 50)
    print("UPDOWN COUNTER DEMO")
    print("=" * 50)
    print("UpDownCounters can go up AND down. Perfect for:")
    print("  - Active connections")
    print("  - Queue size")
    print("  - Items in inventory")
    print()
    
    # Create an up-down counter
    active_connections = meter.create_up_down_counter(
        name="active_connections",
        description="Number of active connections",
        unit="connections"
    )
    
    queue_size = meter.create_up_down_counter(
        name="queue_size",
        description="Items in processing queue",
        unit="items"
    )
    
    print("Simulating connection lifecycle...")
    
    # Simulate connections opening and closing
    for i in range(5):
        # Open connection
        active_connections.add(1, {"pool": "primary"})
        print(f"  Connection opened (+1)")
        time.sleep(0.2)
    
    for i in range(3):
        # Close connection
        active_connections.add(-1, {"pool": "primary"})
        print(f"  Connection closed (-1)")
        time.sleep(0.2)
    
    print("\nSimulating queue operations...")
    
    # Simulate queue operations
    for i in range(10):
        # Add items
        batch_size = random.randint(1, 5)
        queue_size.add(batch_size, {"queue": "orders"})
        print(f"  Added {batch_size} items to queue")
        time.sleep(0.1)
        
        # Process some items
        processed = random.randint(1, 3)
        queue_size.add(-processed, {"queue": "orders"})
        print(f"  Processed {processed} items")
        time.sleep(0.1)


def demonstrate_histogram(meter):
    """Histogram: Distribution of values"""
    
    print("\n" + "=" * 50)
    print("HISTOGRAM DEMO")
    print("=" * 50)
    print("Histograms track distributions. Perfect for:")
    print("  - Request latency")
    print("  - Response sizes")
    print("  - Processing times")
    print()
    
    # Create histograms
    request_duration = meter.create_histogram(
        name="http_request_duration_ms",
        description="HTTP request duration in milliseconds",
        unit="ms"
    )
    
    response_size = meter.create_histogram(
        name="http_response_size_bytes",
        description="HTTP response size in bytes",
        unit="bytes"
    )
    
    print("Simulating requests with varying latencies...")
    
    endpoints = {
        "/api/users": (10, 50),      # Fast endpoint: 10-50ms
        "/api/products": (20, 100),   # Medium endpoint: 20-100ms
        "/api/reports": (100, 500),   # Slow endpoint: 100-500ms
    }
    
    for endpoint, (min_ms, max_ms) in endpoints.items():
        print(f"\n  {endpoint} (typical: {min_ms}-{max_ms}ms)")
        
        for i in range(10):
            # Simulate latency
            latency = random.uniform(min_ms, max_ms)
            
            # Occasionally add outliers
            if random.random() < 0.1:
                latency *= 3  # Slow request
            
            # Record to histogram
            request_duration.record(latency, {"endpoint": endpoint})
            
            # Also record response size
            size = random.randint(100, 10000)
            response_size.record(size, {"endpoint": endpoint})
            
            print(f"    Request {i+1}: {latency:.1f}ms, {size} bytes")
            time.sleep(0.05)


def main():
    print("OpenTelemetry Metrics - Basic Types Demo")
    print("Metrics will be printed to console every 5 seconds")
    print()
    
    meter = setup_metrics("metrics-demo", export_interval_ms=5000)
    
    # Run demonstrations
    demonstrate_counter(meter)
    demonstrate_updown_counter(meter)
    demonstrate_histogram(meter)
    
    # Wait for final export
    print("\n" + "=" * 50)
    print("Waiting for final metrics export...")
    print("=" * 50)
    time.sleep(6)
    
    shutdown_metrics()
    print("\nDone!")


if __name__ == "__main__":
    main()
