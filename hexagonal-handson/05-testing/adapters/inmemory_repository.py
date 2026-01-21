"""
InMemory Adapter - 테스트용 Repository

DB 없이 메모리에서 동작하여 빠른 테스트 가능
"""

from domain.entities import Todo
from domain.ports import TodoRepository


class InMemoryTodoRepository(TodoRepository):
    """메모리 기반 TodoRepository - 테스트용"""
    
    def __init__(self):
        self._todos: dict[int, Todo] = {}
        self._counter = 0
    
    def save(self, todo: Todo) -> Todo:
        if todo.id is None:
            self._counter += 1
            todo.id = self._counter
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
    
    def clear(self):
        """테스트 헬퍼: 데이터 초기화"""
        self._todos.clear()
        self._counter = 0
