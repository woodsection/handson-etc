"""
데이터 레이어: DB 연결과 SQL 쿼리
"""

import sqlite3
from datetime import datetime
from typing import Optional


def get_connection():
    return sqlite3.connect("todos.db")


def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            completed INTEGER DEFAULT 0,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def insert_todo(title: str) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO todos (title, created_at) VALUES (?, ?)",
        (title, datetime.now().isoformat())
    )
    conn.commit()
    todo_id = cursor.lastrowid
    conn.close()
    return todo_id if todo_id else 0


def select_all_todos() -> list[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, completed, created_at FROM todos")
    rows = cursor.fetchall()
    conn.close()
    
    return [
        {
            "id": row[0],
            "title": row[1],
            "completed": bool(row[2]),
            "created_at": row[3]
        }
        for row in rows
    ]


def select_todo_by_id(todo_id: int) -> Optional[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, title, completed, created_at FROM todos WHERE id = ?",
        (todo_id,)
    )
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return None
    
    return {
        "id": row[0],
        "title": row[1],
        "completed": bool(row[2]),
        "created_at": row[3]
    }


def update_todo_completed(todo_id: int, completed: bool) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE todos SET completed = ? WHERE id = ?",
        (int(completed), todo_id)
    )
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0


def delete_todo_by_id(todo_id: int) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0
