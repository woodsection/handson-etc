"""
테스트 시도 - 문제점 체험

실행: pytest test_main.py -v

문제점:
- 실제 DB 파일이 생성됨
- 테스트 간 상태가 공유됨
- 테스트 후 정리 필요
- DB 없이 테스트 불가능
"""

import os
import pytest
from main import init_db, add_todo, list_todos, complete_todo, delete_todo


@pytest.fixture(autouse=True)
def setup_teardown():
    """각 테스트 전후로 DB 초기화/정리"""
    # Setup: DB 초기화
    if os.path.exists("todos.db"):
        os.remove("todos.db")
    init_db()
    
    yield
    
    # Teardown: DB 파일 삭제
    if os.path.exists("todos.db"):
        os.remove("todos.db")


def test_add_todo():
    """할일 추가 테스트 - 실제 DB 필요!"""
    todo_id = add_todo("테스트 할일")
    assert todo_id == 1


def test_add_empty_todo_fails():
    """빈 제목 추가 실패 테스트"""
    with pytest.raises(ValueError):
        add_todo("   ")


def test_list_todos():
    """할일 목록 테스트"""
    add_todo("할일 1")
    add_todo("할일 2")
    
    todos = list_todos()
    assert len(todos) == 2
    assert todos[0]["title"] == "할일 1"


def test_complete_todo():
    """할일 완료 테스트"""
    todo_id = add_todo("완료할 할일")
    
    result = complete_todo(todo_id)
    
    assert result is True
    todos = list_todos()
    assert todos[0]["completed"] is True


def test_delete_todo():
    """할일 삭제 테스트"""
    todo_id = add_todo("삭제할 할일")
    
    result = delete_todo(todo_id)
    
    assert result is True
    assert len(list_todos()) == 0


# 이 테스트의 문제점을 생각해보세요:
# 
# 1. 매번 실제 DB 파일이 생성/삭제됨
# 2. 테스트가 느림 (DB I/O)
# 3. PostgreSQL로 바꾸면 테스트도 수정해야 함
# 4. 비즈니스 로직만 테스트하고 싶은데 DB가 필수
