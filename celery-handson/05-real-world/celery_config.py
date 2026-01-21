"""Production Celery configuration"""

broker_url = 'redis://localhost:6379/0'
result_backend = 'redis://localhost:6379/0'

task_serializer = 'json'
result_serializer = 'json'
accept_content = ['json']

timezone = 'UTC'
enable_utc = True

result_expires = 3600

# Task execution settings
task_acks_late = True  # Acknowledge after task completes
task_reject_on_worker_lost = True  # Requeue if worker dies

# Prefetch settings
worker_prefetch_multiplier = 1  # Only prefetch 1 task at a time

# Task routing
task_routes = {
    'tasks.urgent_*': {'queue': 'high_priority'},
    'tasks.batch_*': {'queue': 'low_priority'},
}

# Default queue
task_default_queue = 'default'

# Rate limiting (global default)
task_annotations = {
    'tasks.api_call': {'rate_limit': '10/m'},
}
