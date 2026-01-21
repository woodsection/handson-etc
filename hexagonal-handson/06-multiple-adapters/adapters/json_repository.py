"""JSON File Adapter - implements TodoRepository for file-based storage"""

import json
from datetime import datetime
from pathlib import Path
from domain.entities import Todo


class JsonTodoRepository:
    """JSON file implementation - human-readable storage
    
    Good for: configuration files, exports, simple persistence
    """
    
    def __init__(self, file_path: str = "todos.json"):
        self.file_path = Path(file_path)
        self._ensure_file()
    
    def _ensure_file(self) -> None:
        """Create file if it doesn't exist"""
        if not self.file_path.exists():
            self._write_data({"todos": [], "next_id": 1})
    
    def _read_data(self) -> dict:
        """Read JSON file"""
        with open(self.file_path) as f:
            return json.load(f)
    
    def _write_data(self, data: dict) -> None:
        """Write JSON file"""
        with open(self.file_path, "w") as f:
            json.dump(data, f, indent=2, default=str)
    
    def _todo_to_dict(self, todo: Todo) -> dict:
        """Convert Todo entity to dict for JSON"""
        return {
            "id": todo.id,
            "title": todo.title,
            "completed": todo.completed,
            "created_at": todo.created_at.isoformat()
        }
    
    def _dict_to_todo(self, d: dict) -> Todo:
        """Convert dict to Todo entity"""
        return Todo(
            id=d["id"],
            title=d["title"],
            completed=d["completed"],
            created_at=datetime.fromisoformat(d["created_at"])
        )
    
    def save(self, todo: Todo) -> Todo:
        data = self._read_data()
        
        if todo.id is None:
            # New todo
            todo.id = data["next_id"]
            data["next_id"] += 1
            data["todos"].append(self._todo_to_dict(todo))
        else:
            # Update existing
            for i, t in enumerate(data["todos"]):
                if t["id"] == todo.id:
                    data["todos"][i] = self._todo_to_dict(todo)
                    break
        
        self._write_data(data)
        return todo
    
    def find_by_id(self, todo_id: int) -> Todo | None:
        data = self._read_data()
        for t in data["todos"]:
            if t["id"] == todo_id:
                return self._dict_to_todo(t)
        return None
    
    def find_all(self) -> list[Todo]:
        data = self._read_data()
        return [self._dict_to_todo(t) for t in data["todos"]]
    
    def delete(self, todo_id: int) -> bool:
        data = self._read_data()
        original_len = len(data["todos"])
        data["todos"] = [t for t in data["todos"] if t["id"] != todo_id]
        
        if len(data["todos"]) < original_len:
            self._write_data(data)
            return True
        return False
