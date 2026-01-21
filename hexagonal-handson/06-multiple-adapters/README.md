# Step 06: Multiple Adapters

## Goal
Demonstrate the real power of hexagonal architecture: **swap implementations
without changing business logic**.

## The Power of Ports

Because our `TodoService` depends on `TodoRepository` **Protocol** (not a concrete class),
we can plug in different implementations:

```
                    ┌─────────────────────┐
                    │    TodoService      │
                    │  (Business Logic)   │
                    └──────────┬──────────┘
                               │
                               │ depends on Protocol
                               ▼
                    ┌─────────────────────┐
                    │   TodoRepository    │
                    │     (Protocol)      │
                    └──────────┬──────────┘
                               │
           ┌───────────────────┼───────────────────┐
           ▼                   ▼                   ▼
    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
    │   SQLite    │    │  In-Memory  │    │    JSON     │
    │  Adapter    │    │   Adapter   │    │   Adapter   │
    └─────────────┘    └─────────────┘    └─────────────┘
```

## File Structure

```
06-multiple-adapters/
├── domain/
│   ├── entities.py     # Todo entity
│   ├── ports.py        # TodoRepository Protocol
│   └── service.py      # TodoService
├── adapters/
│   ├── sqlite_repository.py   # SQLite implementation
│   ├── inmemory_repository.py # In-memory (for tests)
│   └── json_repository.py     # JSON file implementation
├── main.py             # CLI with adapter selection
└── test_all_adapters.py # Same tests, all adapters
```

## Run the Examples

```bash
cd 06-multiple-adapters

# Use SQLite adapter (default)
python main.py add "Learn hexagonal"
python main.py list

# Use JSON file adapter
python main.py --adapter json add "Task in JSON"
python main.py --adapter json list

# Use in-memory adapter (data lost on exit)
python main.py --adapter memory add "Temporary task"
python main.py --adapter memory list

# Run tests - same test suite runs against ALL adapters!
python -m pytest test_all_adapters.py -v
```

## Key Learning

### Same Domain, Different Storage

```python
# main.py - Adapter selection at runtime
def get_repository(adapter_type: str) -> TodoRepository:
    if adapter_type == "sqlite":
        return SQLiteTodoRepository("todos.db")
    elif adapter_type == "json":
        return JsonTodoRepository("todos.json")
    elif adapter_type == "memory":
        return InMemoryTodoRepository()
    raise ValueError(f"Unknown adapter: {adapter_type}")

# Service doesn't care which one!
repo = get_repository(args.adapter)
service = TodoService(repo)
```

### Same Tests, All Adapters

```python
# test_all_adapters.py - Parameterized tests
@pytest.fixture(params=["sqlite", "memory", "json"])
def repository(request):
    """Each test runs 3 times - once per adapter!"""
    if request.param == "sqlite":
        return SQLiteTodoRepository(":memory:")
    elif request.param == "json":
        return JsonTodoRepository(temp_file)
    elif request.param == "memory":
        return InMemoryTodoRepository()

def test_create_and_find(repository):
    # This test runs against SQLite, Memory, AND JSON!
    service = TodoService(repository)
    todo = service.create_todo("Test")
    assert service.get_todo(todo.id) == todo
```

## Real-World Applications

| Adapter | Use Case |
|---------|----------|
| In-Memory | Unit tests, development |
| SQLite | Single-user apps, prototypes |
| PostgreSQL | Production web apps |
| Redis | Caching layer |
| REST API | Microservices communication |
| File (JSON/YAML) | Configuration, exports |

## This Is Hexagonal Architecture!

You've now seen the full pattern:
1. **Domain** at the center - pure business logic
2. **Ports** define what the domain needs (interfaces)
3. **Adapters** implement ports for specific technologies

The domain doesn't know or care about:
- Which database you use
- How data is serialized
- Where data is stored

This makes your code:
- **Testable** - Use in-memory adapter for fast tests
- **Flexible** - Swap databases without changing business logic
- **Maintainable** - Each adapter is isolated and focused
