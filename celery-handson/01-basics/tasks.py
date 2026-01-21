"""
First Celery Tasks

Run the worker:
    celery -A tasks worker --loglevel=info
"""

import time
from celery import Celery

# Create Celery app
app = Celery('tasks')
app.config_from_object('celery_config')


@app.task
def add(x: int, y: int) -> int:
    """Simple addition task"""
    print(f"Adding {x} + {y}")
    return x + y


@app.task
def slow_task(seconds: int = 5) -> str:
    """A task that takes time to complete
    
    Useful for demonstrating async behavior.
    """
    print(f"Starting slow task, will take {seconds} seconds...")
    time.sleep(seconds)
    print("Slow task completed!")
    return f"Finished after {seconds} seconds"


@app.task
def greet(name: str) -> str:
    """Greeting task"""
    return f"Hello, {name}!"
