# Celery Hands-on Tutorial

Learn Celery - the distributed task queue for Python.

## Prerequisites

- Docker & Docker Compose (for Redis broker)
- Python 3.11+
- Basic understanding of async programming concepts

## What You'll Learn

1. **01-basics**: First Celery task, worker, and calling tasks
2. **02-task-types**: Different task patterns (sync, async, chain, group)
3. **03-monitoring**: Flower UI for monitoring tasks
4. **04-beat-scheduler**: Scheduled/periodic tasks
5. **05-real-world**: Production patterns (retries, error handling, priorities)

## Quick Start

```bash
# Start Redis broker
docker compose up -d

# Install dependencies
pip install -r requirements.txt

# Start your first worker (in 01-basics/)
cd 01-basics
celery -A tasks worker --loglevel=info
```

## Project Structure

```
celery-handson/
├── docker-compose.yml     # Redis broker
├── requirements.txt       # Python dependencies
├── 01-basics/             # Your first Celery task
├── 02-task-types/         # Task patterns
├── 03-monitoring/         # Flower UI
├── 04-beat-scheduler/     # Periodic tasks
└── 05-real-world/         # Production patterns
```

## Core Concepts

### What is Celery?

Celery is an asynchronous task queue. It allows you to:
- Run tasks in the background
- Distribute work across multiple workers
- Schedule periodic tasks
- Handle failures and retries

### Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   Client    │────▶│    Broker    │────▶│   Worker    │
│  (Your App) │     │   (Redis)    │     │  (Celery)   │
└─────────────┘     └──────────────┘     └─────────────┘
      │                                        │
      │              ┌──────────────┐          │
      └─────────────▶│   Backend    │◀─────────┘
                     │   (Redis)    │
                     └──────────────┘
```

- **Client**: Your application that sends tasks
- **Broker**: Message queue (Redis in our case)
- **Worker**: Process that executes tasks
- **Backend**: Stores task results (optional)

## Troubleshooting

### Redis connection refused
Make sure Redis is running: `docker compose up -d`

### Worker not picking up tasks
1. Check the broker URL matches between task and worker
2. Ensure you're in the correct directory
3. Check for import errors in worker output

### Tasks stuck in pending
The result backend might not be configured. Check `CELERY_RESULT_BACKEND`.
