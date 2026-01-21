"""Domain Service - pure business logic"""

from datetime import datetime
from .entities import Todo
from .ports import TodoRepository


class TodoService:
    """Todo service - business logic"""
    
    def __init__(self, repository: TodoRepository):
        self._repo = repository
    
    def create_todo(self, title: str) -> Todo:
        if not title.strip():
            raise ValueError("Title cannot be empty")
        if len(title) > 100:
            raise ValueError("Title cannot exceed 100 characters")
        
        todo = Todo(id=None, title=title.strip(), created_at=datetime.now())
        return self._repo.save(todo)
    
    def get_todo(self, todo_id: int) -> Todo | None:
        return self._repo.find_by_id(todo_id)
    
    def list_todos(self) -> list[Todo]:
        return self._repo.find_all()
    
    def complete_todo(self, todo_id: int) -> Todo | None:
        todo = self._repo.find_by_id(todo_id)
        if not todo:
            return None
        if todo.completed:
            return todo
        todo.complete()
        return self._repo.save(todo)
    
    def delete_todo(self, todo_id: int) -> bool:
        return self._repo.delete(todo_id)
    
    def get_stats(self) -> dict:
        todos = self._repo.find_all()
        total = len(todos)
        completed = sum(1 for t in todos if t.completed)
        overdue = sum(1 for t in todos if t.is_overdue())
        return {
            "total": total,
            "completed": completed,
            "pending": total - completed,
            "overdue": overdue,
            "completion_rate": (completed / total * 100) if total > 0 else 0
        }
