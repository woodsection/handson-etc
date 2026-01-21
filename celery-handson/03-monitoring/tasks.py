"""Tasks for monitoring demo"""

import time
import random
from celery import Celery

app = Celery('tasks')
app.config_from_object('celery_config')


@app.task
def quick_task(x: int) -> int:
    """Fast task"""
    return x * 2


@app.task
def slow_task(seconds: float) -> str:
    """Slow task for monitoring"""
    time.sleep(seconds)
    return f"Completed after {seconds}s"


@app.task
def random_task() -> dict:
    """Task with random duration and result"""
    duration = random.uniform(0.1, 2.0)
    time.sleep(duration)
    return {
        "duration": duration,
        "value": random.randint(1, 100)
    }


@app.task
def failing_task():
    """Task that always fails - for error monitoring"""
    raise ValueError("This task always fails!")


@app.task(bind=True, max_retries=3)
def flaky_task(self):
    """Task that sometimes fails and retries"""
    if random.random() < 0.5:
        raise self.retry(countdown=1)
    return "Success!"
