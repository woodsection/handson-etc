"""
Production-Ready Celery Tasks

Run worker:
    celery -A tasks worker -Q default,high_priority,low_priority --loglevel=info
"""

import time
import random
from celery import Celery
from celery.exceptions import MaxRetriesExceededError

app = Celery('tasks')
app.config_from_object('celery_config')


# ============================================================
# 1. RETRIES WITH EXPONENTIAL BACKOFF
# ============================================================

@app.task(
    bind=True,
    max_retries=3,
    autoretry_for=(Exception,),
    retry_backoff=True,  # Exponential backoff
    retry_backoff_max=600,  # Max 10 minutes
    retry_jitter=True,  # Add randomness to prevent thundering herd
)
def fetch_with_auto_retry(self, url: str):
    """Auto-retry with exponential backoff
    
    Uses Celery's built-in retry mechanism.
    """
    print(f"Fetching {url} (attempt {self.request.retries + 1})")
    
    # Simulate occasional failure
    if random.random() < 0.5:
        raise ConnectionError(f"Failed to connect to {url}")
    
    return {"url": url, "status": "success"}


@app.task(bind=True, max_retries=3)
def fetch_with_manual_retry(self, url: str):
    """Manual retry with custom backoff logic"""
    try:
        print(f"Fetching {url} (attempt {self.request.retries + 1})")
        
        # Simulate failure
        if random.random() < 0.5:
            raise ConnectionError("Network error")
        
        return {"url": url, "status": "success"}
        
    except ConnectionError as exc:
        # Custom backoff: 10s, 30s, 90s
        countdown = 10 * (3 ** self.request.retries)
        print(f"Retrying in {countdown}s...")
        raise self.retry(exc=exc, countdown=countdown)


# ============================================================
# 2. ERROR CALLBACKS
# ============================================================

@app.task
def error_callback(request, exc, traceback):
    """Called when a task fails
    
    Use for: alerting, logging, cleanup
    """
    print(f"[ERROR CALLBACK] Task {request.id} failed!")
    print(f"  Exception: {exc}")
    # In production: send to Sentry, PagerDuty, etc.


@app.task
def success_callback(result):
    """Called when a task succeeds"""
    print(f"[SUCCESS CALLBACK] Result: {result}")


@app.task
def risky_operation():
    """Task that might fail"""
    if random.random() < 0.5:
        raise ValueError("Random failure!")
    return "Success!"


# ============================================================
# 3. TASK PRIORITY (Queue Routing)
# ============================================================

@app.task
def urgent_notification(user_id: int, message: str):
    """High priority task - routed to high_priority queue"""
    print(f"[URGENT] Notifying user {user_id}: {message}")
    return {"user_id": user_id, "notified": True}


@app.task
def batch_process(items: list):
    """Low priority task - routed to low_priority queue"""
    print(f"[BATCH] Processing {len(items)} items...")
    time.sleep(2)  # Simulate slow processing
    return {"processed": len(items)}


@app.task
def normal_task(data: str):
    """Default priority task"""
    print(f"[NORMAL] Processing: {data}")
    return data.upper()


# ============================================================
# 4. RATE LIMITING
# ============================================================

@app.task(rate_limit='5/m')  # Max 5 per minute
def api_call(endpoint: str):
    """Rate-limited API call
    
    Prevents overwhelming external services.
    """
    print(f"Calling API: {endpoint}")
    time.sleep(0.5)
    return {"endpoint": endpoint, "response": "OK"}


@app.task(rate_limit='100/h')  # Max 100 per hour
def expensive_operation(resource_id: int):
    """Heavily rate-limited task for expensive operations"""
    print(f"Expensive operation on resource {resource_id}")
    return {"resource_id": resource_id}


# ============================================================
# 5. IDEMPOTENT TASKS
# ============================================================

@app.task(bind=True)
def idempotent_process(self, order_id: int):
    """Idempotent task - safe to retry
    
    Uses task_id as idempotency key.
    """
    task_id = self.request.id
    
    # In production: check if already processed
    # if redis.get(f"processed:{order_id}:{task_id}"):
    #     return {"status": "already_processed"}
    
    print(f"Processing order {order_id} (task: {task_id})")
    
    # Mark as processed
    # redis.set(f"processed:{order_id}:{task_id}", "1", ex=86400)
    
    return {"order_id": order_id, "status": "processed"}


# ============================================================
# 6. TASK TIME LIMITS
# ============================================================

@app.task(
    soft_time_limit=30,  # Raise SoftTimeLimitExceeded after 30s
    time_limit=60,  # Kill task after 60s
)
def long_running_task(duration: int):
    """Task with time limits
    
    soft_time_limit: raises exception (can be caught)
    time_limit: hard kill (cannot be caught)
    """
    from celery.exceptions import SoftTimeLimitExceeded
    
    try:
        print(f"Running for {duration} seconds...")
        for i in range(duration):
            time.sleep(1)
            print(f"Progress: {i+1}/{duration}")
        return "Completed!"
        
    except SoftTimeLimitExceeded:
        print("Soft time limit reached! Cleaning up...")
        return "Interrupted but cleaned up"


# ============================================================
# 7. TASK LOCKING (Prevent Duplicates)
# ============================================================

@app.task(bind=True)
def singleton_task(self, resource_id: int):
    """Task that should only run once at a time per resource
    
    Uses Redis for distributed locking.
    """
    import redis
    
    lock_key = f"lock:singleton:{resource_id}"
    client = redis.Redis.from_url('redis://localhost:6379/0')
    
    # Try to acquire lock
    if not client.set(lock_key, self.request.id, nx=True, ex=300):
        print(f"Task already running for resource {resource_id}")
        return {"status": "skipped", "reason": "already_running"}
    
    try:
        print(f"Processing resource {resource_id}")
        time.sleep(5)  # Simulate work
        return {"resource_id": resource_id, "status": "completed"}
        
    finally:
        # Release lock
        client.delete(lock_key)
