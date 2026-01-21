"""
Application Metrics Example

Demonstrates realistic application metrics patterns:
- HTTP metrics (requests, latency, errors)
- Business metrics (orders, revenue)
- Database metrics (queries, pool)
"""

import time
import random
from dataclasses import dataclass
from typing import Dict, Any
from metrics_config import setup_metrics, shutdown_metrics


@dataclass
class AppMetrics:
    """Container for application metrics"""
    
    def __init__(self, meter):
        # HTTP Metrics
        self.http_requests = meter.create_counter(
            "http_requests_total",
            description="Total HTTP requests"
        )
        
        self.http_request_duration = meter.create_histogram(
            "http_request_duration_seconds",
            description="HTTP request duration in seconds",
            unit="s"
        )
        
        self.http_request_size = meter.create_histogram(
            "http_request_size_bytes",
            description="HTTP request body size",
            unit="bytes"
        )
        
        self.http_response_size = meter.create_histogram(
            "http_response_size_bytes",
            description="HTTP response body size",
            unit="bytes"
        )
        
        # Business Metrics
        self.orders_created = meter.create_counter(
            "orders_created_total",
            description="Total orders created"
        )
        
        self.order_value = meter.create_histogram(
            "order_value_dollars",
            description="Order value in dollars",
            unit="dollars"
        )
        
        self.items_sold = meter.create_counter(
            "items_sold_total",
            description="Total items sold"
        )
        
        # Database Metrics
        self.db_queries = meter.create_counter(
            "db_queries_total",
            description="Total database queries"
        )
        
        self.db_query_duration = meter.create_histogram(
            "db_query_duration_seconds",
            description="Database query duration",
            unit="s"
        )
        
        self.db_pool_connections = meter.create_up_down_counter(
            "db_pool_active_connections",
            description="Active database pool connections"
        )
        
        # Cache Metrics
        self.cache_hits = meter.create_counter(
            "cache_hits_total",
            description="Cache hits"
        )
        
        self.cache_misses = meter.create_counter(
            "cache_misses_total",
            description="Cache misses"
        )


def simulate_request(metrics: AppMetrics, endpoint: str, method: str) -> Dict[str, Any]:
    """Simulate an HTTP request with full metrics"""
    
    start_time = time.time()
    
    # Request attributes
    attrs = {
        "endpoint": endpoint,
        "method": method,
    }
    
    # Simulate request size
    request_size = random.randint(0, 5000) if method in ["POST", "PUT"] else 0
    metrics.http_request_size.record(request_size, attrs)
    
    try:
        # Simulate database call
        db_start = time.time()
        metrics.db_pool_connections.add(1)
        
        time.sleep(random.uniform(0.001, 0.05))  # Simulate query
        
        metrics.db_pool_connections.add(-1)
        metrics.db_queries.add(1, {"operation": "SELECT", "table": "users"})
        metrics.db_query_duration.record(time.time() - db_start, {"operation": "SELECT"})
        
        # Simulate cache
        if random.random() < 0.7:  # 70% cache hit rate
            metrics.cache_hits.add(1, {"cache": "redis"})
        else:
            metrics.cache_misses.add(1, {"cache": "redis"})
        
        # Determine response
        if random.random() < 0.95:  # 95% success rate
            status = "200" if method == "GET" else "201"
        else:
            status = random.choice(["400", "404", "500"])
        
        attrs["status"] = status
        
        # Response size
        response_size = random.randint(100, 50000)
        metrics.http_response_size.record(response_size, attrs)
        
        return {"status": status, "size": response_size}
        
    finally:
        # Always record request metrics
        duration = time.time() - start_time
        metrics.http_requests.add(1, attrs)
        metrics.http_request_duration.record(duration, attrs)


def simulate_order(metrics: AppMetrics, customer_id: str):
    """Simulate order creation with business metrics"""
    
    # Random order details
    items = random.randint(1, 5)
    value = random.uniform(10, 500)
    category = random.choice(["electronics", "clothing", "food", "books"])
    
    # Record metrics
    metrics.orders_created.add(1, {
        "category": category,
        "customer_type": "returning" if random.random() < 0.6 else "new"
    })
    
    metrics.order_value.record(value, {"category": category})
    metrics.items_sold.add(items, {"category": category})
    
    return {"items": items, "value": value, "category": category}


def main():
    print("Application Metrics Demo")
    print("=" * 50)
    print("Simulating a realistic application with:")
    print("  - HTTP requests to various endpoints")
    print("  - Database operations")
    print("  - Cache interactions")
    print("  - Order processing")
    print()
    print("Metrics export every 5 seconds...")
    print("=" * 50)
    
    meter = setup_metrics("ecommerce-app", export_interval_ms=5000)
    metrics = AppMetrics(meter)
    
    # Endpoints with their typical load
    endpoints = [
        ("/api/products", "GET", 0.4),
        ("/api/products/{id}", "GET", 0.2),
        ("/api/cart", "GET", 0.1),
        ("/api/cart", "POST", 0.1),
        ("/api/orders", "POST", 0.05),
        ("/api/users/me", "GET", 0.1),
        ("/api/search", "GET", 0.05),
    ]
    
    print("\nSimulating traffic for 30 seconds...\n")
    
    start = time.time()
    request_count = 0
    order_count = 0
    
    while time.time() - start < 30:
        # Pick random endpoint weighted by probability
        r = random.random()
        cumulative = 0
        for endpoint, method, prob in endpoints:
            cumulative += prob
            if r <= cumulative:
                result = simulate_request(metrics, endpoint, method)
                request_count += 1
                
                # If it was an order endpoint, record business metrics
                if endpoint == "/api/orders" and method == "POST" and result["status"] == "201":
                    order = simulate_order(metrics, f"cust-{random.randint(1, 1000)}")
                    order_count += 1
                    print(f"Order: ${order['value']:.2f} ({order['items']} items, {order['category']})")
                
                break
        
        # Small delay between requests
        time.sleep(random.uniform(0.01, 0.1))
    
    print(f"\n{'=' * 50}")
    print(f"Simulation complete!")
    print(f"  Total requests: {request_count}")
    print(f"  Total orders: {order_count}")
    print(f"{'=' * 50}")
    
    # Wait for final export
    print("\nWaiting for final metrics export...")
    time.sleep(6)
    
    shutdown_metrics()
    print("Done!")


if __name__ == "__main__":
    main()
