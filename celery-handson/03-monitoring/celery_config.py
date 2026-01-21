"""Celery configuration"""

broker_url = 'redis://localhost:6379/0'
result_backend = 'redis://localhost:6379/0'

task_serializer = 'json'
result_serializer = 'json'
accept_content = ['json']

timezone = 'UTC'
enable_utc = True

result_expires = 3600

# Enable task events for Flower monitoring
worker_send_task_events = True
task_send_sent_event = True
