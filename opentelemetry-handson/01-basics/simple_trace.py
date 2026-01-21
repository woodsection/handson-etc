"""
First OpenTelemetry Trace

Run: python simple_trace.py
View: http://localhost:16686 (Jaeger UI)
"""

import time
from config import setup_tracing, shutdown_tracing


def main():
    # Setup tracing
    tracer = setup_tracing("hello-otel")
    
    # Create a trace with nested spans
    with tracer.start_as_current_span("main") as main_span:
        print("Starting main operation...")
        main_span.set_attribute("user.id", "12345")
        
        # Nested span 1
        with tracer.start_as_current_span("fetch-data") as fetch_span:
            print("  Fetching data...")
            fetch_span.set_attribute("db.system", "postgresql")
            fetch_span.set_attribute("db.operation", "SELECT")
            time.sleep(0.1)  # Simulate work
        
        # Nested span 2
        with tracer.start_as_current_span("process-data") as process_span:
            print("  Processing data...")
            process_span.set_attribute("items.count", 42)
            time.sleep(0.05)
            
            # Even deeper nesting
            with tracer.start_as_current_span("transform") as transform_span:
                print("    Transforming...")
                transform_span.set_attribute("transform.type", "json")
                time.sleep(0.02)
        
        # Nested span 3
        with tracer.start_as_current_span("save-result") as save_span:
            print("  Saving result...")
            save_span.set_attribute("cache.hit", False)
            time.sleep(0.03)
    
    print("\nTrace complete!")
    print("View at: http://localhost:16686")
    print("Service: hello-otel")
    
    # Flush traces before exit
    shutdown_tracing()


if __name__ == "__main__":
    main()
