"""
Database Layer - Still tightly coupled to domain

In this step, we're extracting domain logic but the service
still directly depends on this module.
"""

import sqlite3
from datetime import datetime
from domain import Todo

DB_PATH = "todos.db"


def init_db() -> None:
    """Initialize database schema"""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                completed INTEGER DEFAULT 0,
                created_at TEXT NOT NULL
            )
        """)


def save_todo(todo: Todo) -> Todo:
    """Save todo to database, return with ID assigned"""
    with sqlite3.connect(DB_PATH) as conn:
        if todo.id is None:
            # Insert new
            cursor = conn.execute(
                "INSERT INTO todos (title, completed, created_at) VALUES (?, ?, ?)",
                (todo.title, int(todo.completed), todo.created_at.isoformat())
            )
            todo.id = cursor.lastrowid
        else:
            # Update existing
            conn.execute(
                "UPDATE todos SET title=?, completed=?, created_at=? WHERE id=?",
                (todo.title, int(todo.completed), todo.created_at.isoformat(), todo.id)
            )
    return todo


def find_todo_by_id(todo_id: int) -> Todo | None:
    """Find todo by ID"""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT * FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()
        
        if row:
            return Todo(
                id=row["id"],
                title=row["title"],
                completed=bool(row["completed"]),
                created_at=datetime.fromisoformat(row["created_at"])
            )
        return None


def find_all_todos() -> list[Todo]:
    """Get all todos"""
    with sqlite3.connect(DB_PATH) as conn:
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


def delete_todo(todo_id: int) -> bool:
    """Delete todo, return True if deleted"""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
        return cursor.rowcount > 0
