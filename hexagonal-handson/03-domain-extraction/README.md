# Step 03: Domain Extraction

## Goal
Extract pure domain logic from the layered architecture, creating a clean separation
between business rules and infrastructure concerns.

## Key Concept

In Step 02, our `TodoService` directly imported from `db` module:

```python
# Step 02 - Tight coupling
from db import insert_todo, select_all_todos, ...

class TodoService:
    def add_todo(self, title: str) -> int:
        return insert_todo(title)  # Direct dependency!
```

This makes testing hard because we always need a real database.

## What We'll Do

1. Create a `Todo` **entity** - pure Python data class with domain logic
2. Extract business rules into the entity
3. Keep the service, but prepare it for dependency injection

## File Structure

```
03-domain-extraction/
├── domain.py      # Todo entity with business logic
├── service.py     # Service using domain entity (still coupled)
├── db.py          # Database layer
├── main.py        # CLI entry point
└── test_domain.py # Test domain logic WITHOUT database
```

## Run the Example

```bash
cd 03-domain-extraction

# Run the app (same as before)
python main.py add "Learn hexagonal architecture"
python main.py list

# Run domain tests - notice: NO database needed!
python -m pytest test_domain.py -v
```

## Key Learning

The `Todo` entity is now **framework-agnostic**:
- No SQLite imports
- No external dependencies
- Pure Python with business logic
- Easy to test!

```python
# test_domain.py - Look how clean this is!
def test_todo_completion():
    todo = Todo(id=1, title="Test")
    assert not todo.completed
    
    todo.complete()
    
    assert todo.completed
```

## What's Still Wrong?

The `TodoService` still directly calls `db` functions. We'll fix this in Step 04
by introducing **Ports and Adapters**.

## Next Step

Go to `04-ports-adapters/` to see how we completely decouple the domain
from infrastructure using Protocol (interfaces).
