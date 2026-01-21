"""
Domain Service - pure business logic
(Copied from 04-ports-adapters for standalone execution)
"""

from datetime import datetime
from .entities import Todo
from .ports import TodoRepository


class TodoService:
    """Todo service - business logic orchestration"""
    
    def __init__(self, repository: TodoRepository):
        """Inject repository via Protocol - decoupled!"""
        self._repo = repository
    
    def create_todo(self, title: str) -> Todo:
        """Create a new todo"""
        if not title.strip():
            raise ValueError("Title cannot be empty")
        
        if len(title) > 100:
            raise ValueError("Title cannot exceed 100 characters")
        
        todo = Todo(
            id=None,
            title=title.strip(),
            completed=False,
            created_at=datetime.now()
        )
        
        return self._repo.save(todo)
    
    def get_todo(self, todo_id: int) -> Todo | None:
        """Get todo by ID"""
        return self._repo.find_by_id(todo_id)
    
    def list_todos(self) -> list[Todo]:
        """List all todos"""
        return self._repo.find_all()
    
    def complete_todo(self, todo_id: int) -> Todo | None:
        """Mark todo as completed"""
        todo = self._repo.find_by_id(todo_id)
        if not todo:
            return None
        
        if todo.completed:
            return todo
        
        todo.complete()
        return self._repo.save(todo)
    
    def delete_todo(self, todo_id: int) -> bool:
        """Delete todo"""
        return self._repo.delete(todo_id)
    
    def get_stats(self) -> dict:
        """Get statistics"""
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
