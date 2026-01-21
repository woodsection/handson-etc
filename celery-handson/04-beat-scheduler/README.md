# Step 04: Celery Beat - Scheduled Tasks

## Goal
Learn to schedule periodic tasks using Celery Beat.

## What is Celery Beat?

Celery Beat is a scheduler that sends tasks at regular intervals.
It runs alongside your workers.

## Run the Example

### Terminal 1: Start Worker

```bash
cd 04-beat-scheduler
celery -A tasks worker --loglevel=info
```

### Terminal 2: Start Beat Scheduler

```bash
celery -A tasks beat --loglevel=info
```

Or run both together:

```bash
celery -A tasks worker --beat --loglevel=info
```

## Schedule Configuration

```python
from celery.schedules import crontab

app.conf.beat_schedule = {
    # Every 10 seconds
    'heartbeat-every-10s': {
        'task': 'tasks.heartbeat',
        'schedule': 10.0,
    },
    
    # Every minute
    'cleanup-every-minute': {
        'task': 'tasks.cleanup',
        'schedule': crontab(),  # Default: every minute
    },
    
    # Daily at midnight
    'daily-report': {
        'task': 'tasks.daily_report',
        'schedule': crontab(hour=0, minute=0),
    },
    
    # Every Monday at 9am
    'weekly-digest': {
        'task': 'tasks.weekly_digest',
        'schedule': crontab(hour=9, minute=0, day_of_week=1),
    },
    
    # With arguments
    'fetch-with-args': {
        'task': 'tasks.fetch_data',
        'schedule': 30.0,
        'args': ('https://api.example.com/data',),
    },
}
```

## Crontab Examples

| Expression | Meaning |
|------------|---------|
| `crontab()` | Every minute |
| `crontab(minute=0, hour=0)` | Daily at midnight |
| `crontab(minute=0, hour='*/3')` | Every 3 hours |
| `crontab(minute=0, hour=0, day_of_week='mon')` | Monday at midnight |
| `crontab(minute=0, hour=0, day_of_month=1)` | First day of month |

## Files

- `tasks.py` - Tasks with beat_schedule configuration
- `celery_config.py` - Configuration

## Dynamic Schedules

For dynamic schedules (changeable at runtime), use django-celery-beat
with a database backend. That's beyond this tutorial.

## Common Use Cases

1. **Heartbeat/Health checks**: Every few seconds
2. **Cache cleanup**: Every hour
3. **Daily reports**: At specific time
4. **Email digests**: Weekly
5. **Data sync**: Periodic intervals
