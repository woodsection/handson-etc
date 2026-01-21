"""
Call Celery Tasks

Run this after starting the worker:
    python call_task.py
"""

from tasks import add, slow_task, greet


def main():
    print("=" * 50)
    print("Celery Task Examples")
    print("=" * 50)
    
    # 1. Simple sync call (blocks until result)
    print("\n1. Calling add(4, 6) and waiting for result...")
    result = add.delay(4, 6)
    print(f"   Task ID: {result.id}")
    print(f"   Status: {result.status}")
    answer = result.get(timeout=10)  # Wait for result
    print(f"   Result: {answer}")
    
    # 2. Call and check status
    print("\n2. Calling slow_task(3) without waiting...")
    result = slow_task.delay(3)
    print(f"   Task ID: {result.id}")
    print(f"   Status: {result.status}")  # Should be PENDING or STARTED
    print("   (Not waiting for result)")
    
    # 3. Call with apply_async for more control
    print("\n3. Calling greet with 2-second countdown...")
    result = greet.apply_async(args=["World"], countdown=2)
    print(f"   Task ID: {result.id}")
    print(f"   Will execute in 2 seconds...")
    
    # 4. Wait for the greet task
    greeting = result.get(timeout=10)
    print(f"   Result: {greeting}")
    
    # 5. Check the slow task we started earlier
    print("\n4. Let's wait for the slow task now...")
    # Note: We don't have the result object anymore!
    # In real apps, you'd store the task_id
    print("   (In real apps, store task_id to check later)")
    
    print("\n" + "=" * 50)
    print("Done! Check the worker terminal to see task execution.")
    print("=" * 50)


if __name__ == "__main__":
    main()
