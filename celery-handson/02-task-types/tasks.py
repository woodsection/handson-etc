"""
Task Types - Various task definitions for demonstrating patterns

Run worker:
    celery -A tasks worker --loglevel=info
"""

import time
from celery import Celery

app = Celery('tasks')
app.config_from_object('celery_config')


# Basic arithmetic tasks for chaining
@app.task
def add(x: int, y: int) -> int:
    """Add two numbers"""
    print(f"add({x}, {y}) = {x + y}")
    return x + y


@app.task
def multiply(x: int, y: int) -> int:
    """Multiply two numbers"""
    print(f"multiply({x}, {y}) = {x * y}")
    return x * y


@app.task
def subtract(x: int, y: int) -> int:
    """Subtract y from x"""
    print(f"subtract({x}, {y}) = {x - y}")
    return x - y


@app.task
def sum_list(numbers: list[int]) -> int:
    """Sum a list of numbers - useful as chord callback"""
    result = sum(numbers)
    print(f"sum_list({numbers}) = {result}")
    return result


@app.task
def average_list(numbers: list[int]) -> float:
    """Calculate average - chord callback"""
    result = sum(numbers) / len(numbers) if numbers else 0
    print(f"average_list({numbers}) = {result}")
    return result


# Tasks that simulate real work
@app.task
def fetch_url(url: str) -> dict:
    """Simulate fetching a URL"""
    print(f"Fetching {url}...")
    time.sleep(1)  # Simulate network delay
    return {"url": url, "status": 200, "size": len(url) * 100}


@app.task
def process_data(data: dict) -> dict:
    """Process fetched data"""
    print(f"Processing data from {data['url']}...")
    time.sleep(0.5)
    return {
        **data,
        "processed": True,
        "word_count": data["size"] // 10
    }


@app.task
def save_result(data: dict) -> str:
    """Save processed result"""
    print(f"Saving result for {data['url']}...")
    time.sleep(0.2)
    return f"Saved: {data['url']} with {data['word_count']} words"


# Error handling demonstration
@app.task(bind=True, max_retries=3)
def unreliable_task(self, should_fail: bool = False):
    """Task that might fail and retry
    
    bind=True gives access to self for retry()
    """
    print(f"Running unreliable_task (attempt {self.request.retries + 1})")
    
    if should_fail and self.request.retries < 2:
        print("Task failing, will retry...")
        raise self.retry(countdown=2)  # Retry after 2 seconds
    
    return "Success!"
