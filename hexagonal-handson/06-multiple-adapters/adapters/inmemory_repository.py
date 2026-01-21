"""In-Memory Adapter - implements TodoRepository for testing"""

from domain.entities import Todo


class InMemoryTodoRepository:
    """In-memory implementation - perfect for unit tests!
    
    No external dependencies, instant, deterministic.
    """
    
    def __init__(self):
        self._todos: dict[int, Todo] = {}
        self._next_id = 1
    
    def save(self, todo: Todo) -> Todo:
        if todo.id is None:
            todo.id = self._next_id
            self._next_id += 1
        self._todos[todo.id] = todo
        return todo
    
    def find_by_id(self, todo_id: int) -> Todo | None:
        return self._todos.get(todo_id)
    
    def find_all(self) -> list[Todo]:
        return list(self._todos.values())
    
    def delete(self, todo_id: int) -> bool:
        if todo_id in self._todos:
            del self._todos[todo_id]
            return True
        return False
    
    def clear(self) -> None:
        """Test helper - clear all data"""
        self._todos.clear()
        self._next_id = 1
