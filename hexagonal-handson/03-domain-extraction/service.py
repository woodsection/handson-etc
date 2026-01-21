"""
Todo Service - Business logic orchestration

PROBLEM: This service still directly imports from db module.
We've extracted the domain entity, but the coupling remains.

This will be fixed in Step 04 with Ports and Adapters.
"""

from domain import Todo
from db import save_todo, find_todo_by_id, find_all_todos, delete_todo


class TodoService:
    """Todo service - orchestrates business operations
    
    Note: Still tightly coupled to db module!
    """
    
    def create_todo(self, title: str) -> Todo:
        """Create a new todo
        
        Business rules are now in the Todo entity.
        """
        todo = Todo(id=None, title=title)
        
        # Validation is now in the domain!
        todo.validate()
        
        return save_todo(todo)
    
    def get_todo(self, todo_id: int) -> Todo | None:
        """Get todo by ID"""
        return find_todo_by_id(todo_id)
    
    def list_todos(self) -> list[Todo]:
        """List all todos"""
        return find_all_todos()
    
    def complete_todo(self, todo_id: int) -> Todo | None:
        """Mark todo as completed"""
        todo = find_todo_by_id(todo_id)
        if not todo:
            return None
        
        if todo.completed:
            return todo  # Already completed
        
        # Domain logic in entity!
        todo.complete()
        
        return save_todo(todo)
    
    def delete_todo(self, todo_id: int) -> bool:
        """Delete todo"""
        return delete_todo(todo_id)
    
    def get_stats(self) -> dict:
        """Get todo statistics"""
        todos = find_all_todos()
        total = len(todos)
        completed = sum(1 for t in todos if t.completed)
        overdue = sum(1 for t in todos if t.is_overdue())  # Domain method!
        
        return {
            "total": total,
            "completed": completed,
            "pending": total - completed,
            "overdue": overdue,
            "completion_rate": (completed / total * 100) if total > 0 else 0
        }
