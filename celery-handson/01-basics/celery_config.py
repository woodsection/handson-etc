"""Celery configuration"""

# Broker (message transport)
broker_url = 'redis://localhost:6379/0'

# Backend (result storage)
result_backend = 'redis://localhost:6379/0'

# Task settings
task_serializer = 'json'
result_serializer = 'json'
accept_content = ['json']

# Timezone
timezone = 'UTC'
enable_utc = True

# Task result expiration (1 hour)
result_expires = 3600
