# Step 05: Real-World Patterns

## Goal
Learn production-ready patterns: retries, error handling, priorities, and rate limiting.

## Topics

1. **Automatic Retries** - Handle transient failures
2. **Error Handling** - Custom error callbacks
3. **Task Priorities** - Queue prioritization
4. **Rate Limiting** - Control execution rate
5. **Task Routing** - Route tasks to specific queues

## Run the Examples

```bash
# Terminal 1: Start worker with multiple queues
celery -A tasks worker -Q default,high_priority,low_priority --loglevel=info

# Terminal 2: Run examples
python examples.py
```

## Key Patterns

### 1. Retries with Exponential Backoff

```python
@app.task(bind=True, max_retries=3, default_retry_delay=60)
def fetch_api(self, url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        # Exponential backoff: 60s, 120s, 240s
        raise self.retry(exc=exc, countdown=60 * (2 ** self.request.retries))
```

### 2. Error Callbacks

```python
@app.task
def error_handler(request, exc, traceback):
    print(f"Task {request.id} failed: {exc}")
    # Send alert, log to monitoring, etc.

# Link error handler
task.apply_async(link_error=error_handler.s())
```

### 3. Task Priority

```python
# High priority - processed first
urgent_task.apply_async(queue='high_priority')

# Low priority - processed when idle
batch_task.apply_async(queue='low_priority')
```

### 4. Rate Limiting

```python
@app.task(rate_limit='10/m')  # Max 10 per minute
def rate_limited_task():
    pass
```

## Files

- `tasks.py` - Production-ready task patterns
- `celery_config.py` - Configuration with queues
- `examples.py` - Demonstrations
