"""Test suite that runs against ALL adapters!

This is the power of hexagonal architecture:
- Same tests
- Different implementations
- Same expected behavior
"""

import pytest
import tempfile
import os
from domain import TodoService
from adapters import SQLiteTodoRepository, InMemoryTodoRepository, JsonTodoRepository


@pytest.fixture(params=["sqlite", "memory", "json"])
def repository(request, tmp_path):
    """Parametrized fixture - each test runs 3 times!
    
    Once for SQLite, once for Memory, once for JSON.
    """
    if request.param == "sqlite":
        db_path = str(tmp_path / "test.db")
        return SQLiteTodoRepository(db_path)
    elif request.param == "memory":
        return InMemoryTodoRepository()
    elif request.param == "json":
        json_path = str(tmp_path / "test.json")
        return JsonTodoRepository(json_path)


@pytest.fixture
def service(repository):
    """Service with the current adapter"""
    return TodoService(repository)


class TestTodoService:
    """These tests run against all 3 adapters"""
    
    def test_create_todo(self, service):
        """Can create a todo"""
        todo = service.create_todo("Test task")
        
        assert todo.id is not None
        assert todo.title == "Test task"
        assert not todo.completed
    
    def test_create_strips_whitespace(self, service):
        """Title whitespace is stripped"""
        todo = service.create_todo("  Padded title  ")
        
        assert todo.title == "Padded title"
    
    def test_create_empty_title_fails(self, service):
        """Empty title raises ValueError"""
        with pytest.raises(ValueError, match="cannot be empty"):
            service.create_todo("")
    
    def test_create_long_title_fails(self, service):
        """Title > 100 chars raises ValueError"""
        with pytest.raises(ValueError, match="cannot exceed 100"):
            service.create_todo("x" * 101)
    
    def test_get_todo(self, service):
        """Can retrieve a todo by ID"""
        created = service.create_todo("Find me")
        
        found = service.get_todo(created.id)
        
        assert found is not None
        assert found.id == created.id
        assert found.title == "Find me"
    
    def test_get_nonexistent_todo(self, service):
        """Getting nonexistent todo returns None"""
        found = service.get_todo(99999)
        
        assert found is None
    
    def test_list_todos_empty(self, service):
        """Empty list when no todos"""
        todos = service.list_todos()
        
        assert todos == []
    
    def test_list_todos(self, service):
        """Can list all todos"""
        service.create_todo("Task 1")
        service.create_todo("Task 2")
        service.create_todo("Task 3")
        
        todos = service.list_todos()
        
        assert len(todos) == 3
        titles = [t.title for t in todos]
        assert "Task 1" in titles
        assert "Task 2" in titles
        assert "Task 3" in titles
    
    def test_complete_todo(self, service):
        """Can mark todo as completed"""
        todo = service.create_todo("Complete me")
        assert not todo.completed
        
        completed = service.complete_todo(todo.id)
        
        assert completed is not None
        assert completed.completed
    
    def test_complete_already_completed(self, service):
        """Completing already completed todo returns it unchanged"""
        todo = service.create_todo("Already done")
        service.complete_todo(todo.id)
        
        # Complete again
        completed = service.complete_todo(todo.id)
        
        assert completed.completed
    
    def test_complete_nonexistent(self, service):
        """Completing nonexistent todo returns None"""
        result = service.complete_todo(99999)
        
        assert result is None
    
    def test_delete_todo(self, service):
        """Can delete a todo"""
        todo = service.create_todo("Delete me")
        
        deleted = service.delete_todo(todo.id)
        
        assert deleted is True
        assert service.get_todo(todo.id) is None
    
    def test_delete_nonexistent(self, service):
        """Deleting nonexistent todo returns False"""
        deleted = service.delete_todo(99999)
        
        assert deleted is False
    
    def test_stats_empty(self, service):
        """Stats with no todos"""
        stats = service.get_stats()
        
        assert stats["total"] == 0
        assert stats["completed"] == 0
        assert stats["pending"] == 0
        assert stats["completion_rate"] == 0
    
    def test_stats(self, service):
        """Stats calculation"""
        service.create_todo("Task 1")
        task2 = service.create_todo("Task 2")
        service.create_todo("Task 3")
        
        service.complete_todo(task2.id)
        
        stats = service.get_stats()
        
        assert stats["total"] == 3
        assert stats["completed"] == 1
        assert stats["pending"] == 2
        assert stats["completion_rate"] == pytest.approx(33.33, rel=0.1)


class TestAdapterSpecificBehavior:
    """Tests for adapter-specific features"""
    
    def test_inmemory_clear(self):
        """InMemory adapter can clear all data"""
        repo = InMemoryTodoRepository()
        service = TodoService(repo)
        
        service.create_todo("Task 1")
        service.create_todo("Task 2")
        assert len(service.list_todos()) == 2
        
        repo.clear()
        
        assert len(service.list_todos()) == 0
    
    def test_sqlite_persistence(self, tmp_path):
        """SQLite adapter persists data"""
        db_path = str(tmp_path / "persist.db")
        
        # Create and add data
        repo1 = SQLiteTodoRepository(db_path)
        service1 = TodoService(repo1)
        service1.create_todo("Persistent task")
        
        # New instance should see the data
        repo2 = SQLiteTodoRepository(db_path)
        service2 = TodoService(repo2)
        todos = service2.list_todos()
        
        assert len(todos) == 1
        assert todos[0].title == "Persistent task"
    
    def test_json_persistence(self, tmp_path):
        """JSON adapter persists data"""
        json_path = str(tmp_path / "persist.json")
        
        # Create and add data
        repo1 = JsonTodoRepository(json_path)
        service1 = TodoService(repo1)
        service1.create_todo("JSON task")
        
        # New instance should see the data
        repo2 = JsonTodoRepository(json_path)
        service2 = TodoService(repo2)
        todos = service2.list_todos()
        
        assert len(todos) == 1
        assert todos[0].title == "JSON task"
