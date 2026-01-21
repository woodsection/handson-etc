# Step 03: Monitoring with Flower

## Goal
Learn to monitor Celery tasks using Flower web UI.

## Start Flower

### Option 1: Docker Compose (Recommended)

```bash
# From celery-handson directory
cd ..
docker compose --profile monitoring up -d

# Flower is now at http://localhost:5555
```

### Option 2: Run Locally

```bash
# Install flower
pip install flower

# Run flower
celery -A tasks flower --port=5555
```

## Access Flower UI

Open http://localhost:5555 in your browser.

## Flower Features

### 1. Dashboard
- Active workers
- Task statistics
- Broker status

### 2. Tasks Tab
- All executed tasks
- Task states (SUCCESS, FAILURE, PENDING)
- Execution time
- Arguments and results

### 3. Workers Tab
- Worker status
- Processed tasks count
- Active tasks
- CPU/Memory usage

### 4. Monitor Tab
- Real-time task execution
- Task rate graphs

## Generate Sample Traffic

```bash
# Terminal 1: Start worker
celery -A tasks worker --loglevel=info

# Terminal 2: Generate tasks
python generate_tasks.py
```

Watch the Flower UI update in real-time!

## Flower API

Flower also provides a REST API:

```bash
# List workers
curl http://localhost:5555/api/workers

# List tasks
curl http://localhost:5555/api/tasks

# Get task info
curl http://localhost:5555/api/task/info/<task-id>
```

## Files

- `tasks.py` - Task definitions
- `celery_config.py` - Configuration
- `generate_tasks.py` - Script to generate sample tasks
