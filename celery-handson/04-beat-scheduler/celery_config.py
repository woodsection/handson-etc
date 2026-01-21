"""Celery configuration"""

broker_url = 'redis://localhost:6379/0'
result_backend = 'redis://localhost:6379/0'

task_serializer = 'json'
result_serializer = 'json'
accept_content = ['json']

timezone = 'UTC'
enable_utc = True

result_expires = 3600

# Beat scheduler settings
beat_schedule_filename = 'celerybeat-schedule'
