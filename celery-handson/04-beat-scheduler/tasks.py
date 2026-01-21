"""
Scheduled Tasks with Celery Beat

Run worker:
    celery -A tasks worker --loglevel=info

Run beat (in separate terminal):
    celery -A tasks beat --loglevel=info

Or combined:
    celery -A tasks worker --beat --loglevel=info
"""

from datetime import datetime
from celery import Celery
from celery.schedules import crontab

app = Celery('tasks')
app.config_from_object('celery_config')


# Define scheduled tasks
app.conf.beat_schedule = {
    # Run every 10 seconds - good for demos
    'heartbeat-every-10s': {
        'task': 'tasks.heartbeat',
        'schedule': 10.0,
    },
    
    # Run every 30 seconds
    'stats-every-30s': {
        'task': 'tasks.collect_stats',
        'schedule': 30.0,
    },
    
    # Run every minute using crontab
    'cleanup-every-minute': {
        'task': 'tasks.cleanup_old_data',
        'schedule': crontab(),  # Every minute
    },
    
    # Run every 5 minutes
    'health-check-every-5min': {
        'task': 'tasks.health_check',
        'schedule': crontab(minute='*/5'),
    },
    
    # Task with arguments
    'fetch-api-data': {
        'task': 'tasks.fetch_external_api',
        'schedule': 60.0,
        'args': ('https://api.example.com/data',),
        'kwargs': {'timeout': 30},
    },
}


# Task definitions

@app.task
def heartbeat():
    """Simple heartbeat task - runs frequently"""
    now = datetime.now().strftime('%H:%M:%S')
    print(f"[{now}] Heartbeat - System alive!")
    return f"Heartbeat at {now}"


@app.task
def collect_stats():
    """Collect and log system statistics"""
    import random
    
    stats = {
        'cpu_usage': random.uniform(10, 90),
        'memory_usage': random.uniform(30, 80),
        'active_users': random.randint(10, 1000),
        'timestamp': datetime.now().isoformat()
    }
    
    print(f"Stats collected: CPU={stats['cpu_usage']:.1f}%, "
          f"Memory={stats['memory_usage']:.1f}%, "
          f"Users={stats['active_users']}")
    
    return stats


@app.task
def cleanup_old_data():
    """Clean up old/stale data"""
    now = datetime.now().strftime('%H:%M:%S')
    # Simulate cleanup
    items_cleaned = 0  # In real app, would actually clean up
    print(f"[{now}] Cleanup task: removed {items_cleaned} old items")
    return {'items_cleaned': items_cleaned}


@app.task
def health_check():
    """Perform health checks on external services"""
    checks = {
        'database': True,
        'cache': True,
        'external_api': True,
    }
    
    all_healthy = all(checks.values())
    status = "HEALTHY" if all_healthy else "UNHEALTHY"
    
    print(f"Health check: {status} - {checks}")
    return {'status': status, 'checks': checks}


@app.task
def fetch_external_api(url: str, timeout: int = 30):
    """Fetch data from external API periodically"""
    print(f"Fetching from {url} (timeout={timeout}s)...")
    # Simulate API call
    return {'url': url, 'status': 'success', 'data_size': 1024}


# On-demand tasks (not scheduled)

@app.task
def send_report(report_type: str):
    """Send report - called on-demand, not scheduled"""
    print(f"Sending {report_type} report...")
    return f"{report_type} report sent!"
