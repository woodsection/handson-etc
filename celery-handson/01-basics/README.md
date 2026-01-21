# Step 01: Celery Basics

## Goal
Create your first Celery task, run a worker, and call the task.

## Prerequisites

```bash
# From celery-handson directory
cd ..
docker compose up -d  # Start Redis
pip install -r requirements.txt
```

## Files in This Step

- `tasks.py` - Task definitions
- `call_task.py` - Client that calls tasks
- `celery_config.py` - Celery configuration

## Run the Example

### Terminal 1: Start the Worker

```bash
cd 01-basics
celery -A tasks worker --loglevel=info
```

You should see:
```
[celery] v5.3.x
[config]
    .> app:         tasks:0x...
    .> transport:   redis://localhost:6379/0
    .> results:     redis://localhost:6379/0
[queues]
    .> celery       exchange=celery(direct) key=celery
[tasks]
    . tasks.add
    . tasks.slow_task
```

### Terminal 2: Call Tasks

```bash
python call_task.py
```

## Key Concepts

### 1. Celery App

```python
from celery import Celery

app = Celery(
    'tasks',
    broker='redis://localhost:6379/0',    # Where to send tasks
    backend='redis://localhost:6379/0'     # Where to store results
)
```

### 2. Define a Task

```python
@app.task
def add(x, y):
    return x + y
```

### 3. Call a Task

```python
# Asynchronous (returns immediately)
result = add.delay(4, 6)

# Or with more control
result = add.apply_async(args=[4, 6], countdown=10)

# Get the result (blocks until ready)
print(result.get(timeout=10))
```

### 4. Task States

- **PENDING**: Task is waiting to be executed
- **STARTED**: Task has started
- **SUCCESS**: Task completed successfully
- **FAILURE**: Task raised an exception
- **RETRY**: Task is being retried

## Exercises

1. Create a `multiply` task and call it
2. Create a task that takes 5 seconds to complete
3. Try calling a task without waiting for the result

## What's Next?

Go to `02-task-types/` to learn about different task patterns:
- Chaining tasks
- Grouping parallel tasks
- Handling errors
