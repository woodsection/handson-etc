"""
Domain Tests - NO DATABASE REQUIRED!

This is the key benefit of extracting domain logic:
we can test business rules in complete isolation.
"""

import pytest
from datetime import datetime, timedelta
from domain import Todo


class TestTodoEntity:
    """Test Todo domain entity"""
    
    def test_create_todo(self):
        """Can create a todo with basic attributes"""
        todo = Todo(id=None, title="Learn hexagonal architecture")
        
        assert todo.id is None
        assert todo.title == "Learn hexagonal architecture"
        assert todo.completed is False
        assert todo.created_at is not None
    
    def test_complete_todo(self):
        """Can mark todo as completed"""
        todo = Todo(id=1, title="Test task")
        assert not todo.completed
        
        todo.complete()
        
        assert todo.completed
    
    def test_uncomplete_todo(self):
        """Can mark completed todo as not completed"""
        todo = Todo(id=1, title="Test task", completed=True)
        
        todo.uncomplete()
        
        assert not todo.completed
    
    def test_completed_todo_is_not_overdue(self):
        """Completed todos are never overdue"""
        old_date = datetime.now() - timedelta(days=30)
        todo = Todo(
            id=1,
            title="Old completed task",
            completed=True,
            created_at=old_date
        )
        
        assert not todo.is_overdue()
    
    def test_recent_incomplete_todo_is_not_overdue(self):
        """Recent incomplete todos are not overdue"""
        todo = Todo(id=1, title="New task", completed=False)
        
        assert not todo.is_overdue()
    
    def test_old_incomplete_todo_is_overdue(self):
        """Old incomplete todos are overdue"""
        old_date = datetime.now() - timedelta(days=10)
        todo = Todo(
            id=1,
            title="Old task",
            completed=False,
            created_at=old_date
        )
        
        assert todo.is_overdue(days=7)
    
    def test_custom_overdue_threshold(self):
        """Can specify custom overdue threshold"""
        date_3_days_ago = datetime.now() - timedelta(days=3)
        todo = Todo(
            id=1,
            title="Task",
            completed=False,
            created_at=date_3_days_ago
        )
        
        assert not todo.is_overdue(days=7)  # Default: not overdue
        assert todo.is_overdue(days=2)       # Custom: overdue


class TestTodoValidation:
    """Test domain validation rules"""
    
    def test_valid_title(self):
        """Valid title passes validation"""
        todo = Todo(id=None, title="Valid title")
        
        # Should not raise
        todo.validate()
    
    def test_empty_title_fails(self):
        """Empty title fails validation"""
        todo = Todo(id=None, title="")
        
        with pytest.raises(ValueError, match="cannot be empty"):
            todo.validate()
    
    def test_whitespace_only_title_fails(self):
        """Whitespace-only title fails validation"""
        todo = Todo(id=None, title="   ")
        
        with pytest.raises(ValueError, match="cannot be empty"):
            todo.validate()
    
    def test_title_too_long_fails(self):
        """Title exceeding 100 chars fails validation"""
        long_title = "x" * 101
        todo = Todo(id=None, title=long_title)
        
        with pytest.raises(ValueError, match="cannot exceed 100"):
            todo.validate()
    
    def test_title_at_limit_passes(self):
        """Title exactly at 100 chars passes"""
        title_100 = "x" * 100
        todo = Todo(id=None, title=title_100)
        
        # Should not raise
        todo.validate()


class TestTodoRepresentation:
    """Test string representation"""
    
    def test_incomplete_todo_string(self):
        """Incomplete todo shows [ ]"""
        todo = Todo(id=1, title="My task", completed=False)
        
        assert str(todo) == "[ ] My task"
    
    def test_completed_todo_string(self):
        """Completed todo shows [x]"""
        todo = Todo(id=1, title="My task", completed=True)
        
        assert str(todo) == "[x] My task"
