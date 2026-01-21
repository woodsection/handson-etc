"""
전통적인 단일 파일 구조의 Todo 앱

문제점:
1. DB 로직과 비즈니스 로직이 섞여 있음
2. 테스트하려면 실제 DB가 필요
3. DB를 바꾸려면 전체 코드 수정 필요
4. CLI와 로직이 결합되어 재사용 불가
"""

import sqlite3
from datetime import datetime


# 글로벌 DB 연결 - 테스트하기 어려움!
def get_connection():
    return sqlite3.connect("todos.db")


def init_db():
    """DB 초기화"""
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


def add_todo(title: str) -> int:
    """할일 추가 - DB 로직과 비즈니스 로직이 섞여 있음"""
    if not title.strip():
        raise ValueError("제목은 비어있을 수 없습니다")
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO todos (title, created_at) VALUES (?, ?)",
        (title, datetime.now().isoformat())
    )
    conn.commit()
    todo_id = cursor.lastrowid
    conn.close()
    return todo_id


def list_todos() -> list[dict]:
    """할일 목록 조회"""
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


def complete_todo(todo_id: int) -> bool:
    """할일 완료 처리"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE todos SET completed = 1 WHERE id = ?",
        (todo_id,)
    )
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0


def delete_todo(todo_id: int) -> bool:
    """할일 삭제"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0


# CLI 인터페이스 - 비즈니스 로직과 결합됨
def main():
    init_db()
    
    while True:
        print("\n=== Todo 앱 ===")
        print("1. 할일 추가")
        print("2. 할일 목록")
        print("3. 할일 완료")
        print("4. 할일 삭제")
        print("5. 종료")
        
        choice = input("\n선택: ").strip()
        
        if choice == "1":
            title = input("할일 제목: ")
            try:
                todo_id = add_todo(title)
                print(f"추가됨 (ID: {todo_id})")
            except ValueError as e:
                print(f"오류: {e}")
        
        elif choice == "2":
            todos = list_todos()
            if not todos:
                print("할일이 없습니다")
            for todo in todos:
                status = "완료" if todo["completed"] else "미완료"
                print(f"[{todo['id']}] {todo['title']} ({status})")
        
        elif choice == "3":
            todo_id = int(input("완료할 할일 ID: "))
            if complete_todo(todo_id):
                print("완료 처리됨")
            else:
                print("할일을 찾을 수 없음")
        
        elif choice == "4":
            todo_id = int(input("삭제할 할일 ID: "))
            if delete_todo(todo_id):
                print("삭제됨")
            else:
                print("할일을 찾을 수 없음")
        
        elif choice == "5":
            print("종료합니다")
            break
        
        else:
            print("잘못된 선택입니다")


if __name__ == "__main__":
    main()
