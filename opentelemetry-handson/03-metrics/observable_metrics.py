"""
Observable (Async) Metrics

Demonstrates:
- Observable Gauge: Sampled value at collection time
- Observable Counter: Monotonic sampled value
- Observable UpDownCounter: Sampled value that can go up/down

These are "pull-based" metrics where the value is fetched
when metrics are collected, not pushed when events occur.
"""

import time
import random
import threading
import psutil  # pip install psutil (optional - for real system metrics)
from typing import Iterable
from metrics_config import setup_metrics, shutdown_metrics
from opentelemetry.metrics import Observation, CallbackOptions


# Simulated application state
class ApplicationState:
    """Simulates changing application state"""
    
    def __init__(self):
        self.active_users = 0
        self.cache_size_mb = 0
        self.queue_depth = 0
        self.total_processed = 0
        self._lock = threading.Lock()
    
    def simulate_changes(self):
        """Called periodically to simulate state changes"""
        with self._lock:
            # Active users fluctuate
            self.active_users = max(0, self.active_users + random.randint(-5, 10))
            
            # Cache grows and occasionally gets cleared
            if random.random() < 0.1:
                self.cache_size_mb = 0  # Cache clear
            else:
                self.cache_size_mb = min(1024, self.cache_size_mb + random.randint(0, 50))
            
            # Queue depth fluctuates
            self.queue_depth = max(0, self.queue_depth + random.randint(-20, 30))
            
            # Total processed always increases
            self.total_processed += random.randint(1, 100)


# Global state
app_state = ApplicationState()


def observe_active_users(options: CallbackOptions) -> Iterable[Observation]:
    """Observable gauge callback for active users"""
    yield Observation(
        app_state.active_users,
        {"service": "api", "region": "us-west"}
    )


def observe_cache_size(options: CallbackOptions) -> Iterable[Observation]:
    """Observable gauge callback for cache size"""
    yield Observation(
        app_state.cache_size_mb,
        {"cache": "redis"}
    )


def observe_queue_depth(options: CallbackOptions) -> Iterable[Observation]:
    """Observable up-down counter for queue depth"""
    yield Observation(
        app_state.queue_depth,
        {"queue": "orders"}
    )


def observe_total_processed(options: CallbackOptions) -> Iterable[Observation]:
    """Observable counter for total items processed"""
    yield Observation(
        app_state.total_processed,
        {"processor": "worker-1"}
    )


# System metrics (requires psutil)
def observe_cpu_percent(options: CallbackOptions) -> Iterable[Observation]:
    """Observable gauge for CPU usage"""
    try:
        cpu = psutil.cpu_percent(interval=None)
        yield Observation(cpu, {"host": "localhost"})
    except Exception:
        yield Observation(random.uniform(10, 80), {"host": "localhost"})


def observe_memory_percent(options: CallbackOptions) -> Iterable[Observation]:
    """Observable gauge for memory usage"""
    try:
        mem = psutil.virtual_memory().percent
        yield Observation(mem, {"host": "localhost"})
    except Exception:
        yield Observation(random.uniform(30, 70), {"host": "localhost"})


def observe_disk_usage(options: CallbackOptions) -> Iterable[Observation]:
    """Observable gauge for disk usage by mountpoint"""
    try:
        for partition in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                yield Observation(
                    usage.percent,
                    {"mountpoint": partition.mountpoint}
                )
            except PermissionError:
                continue
    except Exception:
        yield Observation(random.uniform(20, 60), {"mountpoint": "/"})


def observe_open_files(options: CallbackOptions) -> Iterable[Observation]:
    """Observable gauge for open file descriptors"""
    try:
        import os
        # This is Linux-specific
        pid = os.getpid()
        fd_count = len(os.listdir(f'/proc/{pid}/fd'))
        yield Observation(fd_count, {"pid": str(pid)})
    except Exception:
        yield Observation(random.randint(10, 100), {"pid": "current"})


def main():
    print("Observable (Async) Metrics Demo")
    print("=" * 50)
    print("Observable metrics are 'pulled' at collection time,")
    print("not 'pushed' when events occur.")
    print()
    print("Use cases:")
    print("  - System metrics (CPU, memory, disk)")
    print("  - Current state metrics (active users, queue depth)")
    print("  - Metrics from external systems")
    print("=" * 50)
    
    meter = setup_metrics("observable-demo", export_interval_ms=5000)
    
    # Register application state observables
    meter.create_observable_gauge(
        "app_active_users",
        callbacks=[observe_active_users],
        description="Currently active users",
        unit="users"
    )
    
    meter.create_observable_gauge(
        "app_cache_size_mb",
        callbacks=[observe_cache_size],
        description="Cache size in megabytes",
        unit="MB"
    )
    
    meter.create_observable_up_down_counter(
        "app_queue_depth",
        callbacks=[observe_queue_depth],
        description="Current queue depth",
        unit="items"
    )
    
    meter.create_observable_counter(
        "app_total_processed",
        callbacks=[observe_total_processed],
        description="Total items processed (monotonic)",
        unit="items"
    )
    
    # Register system metrics
    meter.create_observable_gauge(
        "system_cpu_percent",
        callbacks=[observe_cpu_percent],
        description="CPU usage percentage",
        unit="percent"
    )
    
    meter.create_observable_gauge(
        "system_memory_percent",
        callbacks=[observe_memory_percent],
        description="Memory usage percentage",
        unit="percent"
    )
    
    meter.create_observable_gauge(
        "system_disk_percent",
        callbacks=[observe_disk_usage],
        description="Disk usage percentage by mountpoint",
        unit="percent"
    )
    
    print("\nRunning for 30 seconds...")
    print("State changes every second, metrics collected every 5 seconds.")
    print()
    
    start = time.time()
    while time.time() - start < 30:
        app_state.simulate_changes()
        print(f"State: users={app_state.active_users}, "
              f"cache={app_state.cache_size_mb}MB, "
              f"queue={app_state.queue_depth}, "
              f"processed={app_state.total_processed}")
        time.sleep(1)
    
    print("\n" + "=" * 50)
    print("Waiting for final metrics export...")
    time.sleep(6)
    
    shutdown_metrics()
    print("Done!")


if __name__ == "__main__":
    main()
