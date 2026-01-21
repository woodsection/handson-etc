"""
SQLite Adapter - TodoRepository의 SQLite 구현체
"""

import sqlite3
from datetime import datetime
from domain.entities import Todo
from domain.ports import TodoRepository


class SqliteTodoRepository(TodoRepository):
    """SQLite를 사용한 TodoRepository 구현"""
    
    def __init__(self, db_path: str = "todos.db"):
        self._db_path = db_path
        self._init_db()
    
    def _get_connection(self):
        return sqlite3.connect(self._db_path)
    
    def _init_db(self):
        conn = self._get_connection()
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
    
    def _row_to_entity(self, row: tuple) -> Todo:
        """DB row → 도메인 엔티티 변환"""
        return Todo(
            id=row[0],
            title=row[1],
            completed=bool(row[2]),
            created_at=datetime.fromisoformat(row[3])
        )
    
    def save(self, todo: Todo) -> Todo:
        """할일 저장"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        if todo.id is None:
            # 새 할일 생성
            cursor.execute(
                "INSERT INTO todos (title, completed, created_at) VALUES (?, ?, ?)",
                (todo.title, int(todo.completed), todo.created_at.isoformat())
            )
            todo.id = cursor.lastrowid
        else:
            # 기존 할일 수정
            cursor.execute(
                "UPDATE todos SET title = ?, completed = ? WHERE id = ?",
                (todo.title, int(todo.completed), todo.id)
            )
        
        conn.commit()
        conn.close()
        return todo
    
    def find_by_id(self, todo_id: int) -> Todo | None:
        """ID로 조회"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, title, completed, created_at FROM todos WHERE id = ?",
            (todo_id,)
        )
        row = cursor.fetchone()
        conn.close()
        
        return self._row_to_entity(row) if row else None
    
    def find_all(self) -> list[Todo]:
        """전체 조회"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, completed, created_at FROM todos")
        rows = cursor.fetchall()
        conn.close()
        
        return [self._row_to_entity(row) for row in rows]
    
    def delete(self, todo_id: int) -> bool:
        """삭제"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected > 0
