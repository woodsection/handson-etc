# Step 02: Task Types and Patterns

## Goal
Learn different task execution patterns: chains, groups, chords, and error handling.

## Run the Examples

```bash
# Terminal 1: Start worker
celery -A tasks worker --loglevel=info

# Terminal 2: Run examples
python examples.py
```

## Task Patterns

### 1. Chain - Sequential Tasks

Tasks execute one after another, passing results forward.

```python
from celery import chain

# add(2, 2) -> multiply(result, 10) -> subtract(result, 5)
workflow = chain(
    add.s(2, 2),        # 4
    multiply.s(10),     # 40
    subtract.s(5)       # 35
)
result = workflow.apply_async()
print(result.get())  # 35
```

### 2. Group - Parallel Tasks

Tasks execute in parallel.

```python
from celery import group

# Run 3 additions in parallel
workflow = group(
    add.s(1, 1),
    add.s(2, 2),
    add.s(3, 3)
)
result = workflow.apply_async()
print(result.get())  # [2, 4, 6]
```

### 3. Chord - Parallel + Callback

Run tasks in parallel, then call a callback with all results.

```python
from celery import chord

# Sum the results of parallel additions
workflow = chord(
    [add.s(i, i) for i in range(5)],
    sum_list.s()
)
result = workflow.apply_async()
print(result.get())  # 0+2+4+6+8 = 20
```

### 4. Signatures (`.s()` and `.si()`)

```python
# .s() - Partial signature (receives previous result)
add.s(10)  # Will receive x from previous task

# .si() - Immutable signature (ignores previous result)
add.si(5, 5)  # Always adds 5 + 5
```

## Files

- `tasks.py` - Task definitions
- `celery_config.py` - Configuration
- `examples.py` - Pattern demonstrations

## Exercises

1. Create a chain that: fetch_data -> process -> save
2. Create a group that processes 10 items in parallel
3. Create a chord that calculates average of parallel results
