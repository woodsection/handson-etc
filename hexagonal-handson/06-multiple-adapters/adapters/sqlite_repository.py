"""SQLite Adapter - implements TodoRepository for SQLite storage"""

import sqlite3
from datetime import datetime
from domain.entities import Todo


class SQLiteTodoRepository:
    """SQLite implementation of TodoRepository"""
    
    def __init__(self, db_path: str = "todos.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS todos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    completed INTEGER DEFAULT 0,
                    created_at TEXT NOT NULL
                )
            """)
    
    def save(self, todo: Todo) -> Todo:
        with sqlite3.connect(self.db_path) as conn:
            if todo.id is None:
                cursor = conn.execute(
                    "INSERT INTO todos (title, completed, created_at) VALUES (?, ?, ?)",
                    (todo.title, int(todo.completed), todo.created_at.isoformat())
                )
                todo.id = cursor.lastrowid
            else:
                conn.execute(
                    "UPDATE todos SET title=?, completed=?, created_at=? WHERE id=?",
                    (todo.title, int(todo.completed), todo.created_at.isoformat(), todo.id)
                )
        return todo
    
    def find_by_id(self, todo_id: int) -> Todo | None:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
            if row:
                return Todo(
                    id=row["id"],
                    title=row["title"],
                    completed=bool(row["completed"]),
                    created_at=datetime.fromisoformat(row["created_at"])
                )
        return None
    
    def find_all(self) -> list[Todo]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("SELECT * FROM todos ORDER BY id").fetchall()
            return [
                Todo(
                    id=row["id"],
                    title=row["title"],
                    completed=bool(row["completed"]),
                    created_at=datetime.fromisoformat(row["created_at"])
                )
                for row in rows
            ]
    
    def delete(self, todo_id: int) -> bool:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
            return cursor.rowcount > 0
