"""
Real-World Pattern Examples

Run worker first:
    celery -A tasks worker -Q default,high_priority,low_priority --loglevel=info
"""

from tasks import (
    fetch_with_auto_retry,
    fetch_with_manual_retry,
    risky_operation,
    error_callback,
    success_callback,
    urgent_notification,
    batch_process,
    normal_task,
    api_call,
    long_running_task,
)


def example_retries():
    """Demonstrate retry patterns"""
    print("\n" + "=" * 50)
    print("RETRIES: Auto and Manual")
    print("=" * 50)
    
    # Auto retry
    result = fetch_with_auto_retry.delay("https://api.example.com/data")
    print(f"Auto retry task: {result.id}")
    
    # Manual retry
    result = fetch_with_manual_retry.delay("https://api.example.com/users")
    print(f"Manual retry task: {result.id}")
    
    print("Watch worker logs to see retry behavior")


def example_callbacks():
    """Demonstrate error/success callbacks"""
    print("\n" + "=" * 50)
    print("CALLBACKS: Error and Success")
    print("=" * 50)
    
    # Task with callbacks
    result = risky_operation.apply_async(
        link=success_callback.s(),
        link_error=error_callback.s(),
    )
    
    print(f"Risky task: {result.id}")
    print("Callback will be triggered on success/failure")


def example_priority():
    """Demonstrate task priority with queues"""
    print("\n" + "=" * 50)
    print("PRIORITY: Queue-based")
    print("=" * 50)
    
    # These go to their respective queues based on task_routes config
    
    # High priority - routed automatically by name pattern
    urgent_notification.delay(user_id=123, message="Server is down!")
    
    # Low priority - routed automatically
    batch_process.delay(items=list(range(100)))
    
    # Normal priority
    normal_task.delay(data="hello world")
    
    # Explicit queue override
    normal_task.apply_async(
        args=["this is urgent"],
        queue="high_priority"
    )
    
    print("Check worker to see queue processing")


def example_rate_limiting():
    """Demonstrate rate limiting"""
    print("\n" + "=" * 50)
    print("RATE LIMITING")
    print("=" * 50)
    
    print("Sending 10 API calls (rate limit: 5/minute)...")
    
    for i in range(10):
        api_call.delay(f"/endpoint/{i}")
    
    print("Watch worker - only 5 per minute will execute")


def example_time_limits():
    """Demonstrate time limits"""
    print("\n" + "=" * 50)
    print("TIME LIMITS")
    print("=" * 50)
    
    # This should complete
    result1 = long_running_task.delay(5)
    print(f"Short task (5s): {result1.id}")
    
    # This will hit soft limit at 30s
    result2 = long_running_task.delay(45)
    print(f"Long task (45s, will timeout): {result2.id}")


def main():
    print("=" * 50)
    print("Real-World Celery Patterns")
    print("=" * 50)
    print("\nMake sure worker is running:")
    print("  celery -A tasks worker -Q default,high_priority,low_priority --loglevel=info")
    
    example_retries()
    example_callbacks()
    example_priority()
    example_rate_limiting()
    example_time_limits()
    
    print("\n" + "=" * 50)
    print("All examples submitted!")
    print("Watch the worker logs to see execution.")
    print("=" * 50)


if __name__ == "__main__":
    main()
