"""
Service 테스트 - 여전히 DB가 필요한 문제

실행: pytest test_service.py -v
"""

import os
import pytest
from db import init_db
from service import TodoService


@pytest.fixture(autouse=True)
def setup_teardown():
    if os.path.exists("todos.db"):
        os.remove("todos.db")
    init_db()
    yield
    if os.path.exists("todos.db"):
        os.remove("todos.db")


@pytest.fixture
def service():
    return TodoService()


def test_add_todo(service):
    """할일 추가 - 여전히 실제 DB 필요!"""
    todo_id = service.add_todo("테스트 할일")
    assert todo_id == 1


def test_add_empty_todo_fails(service):
    """빈 제목 검증 - 비즈니스 로직"""
    with pytest.raises(ValueError, match="비어있을 수 없습니다"):
        service.add_todo("   ")


def test_add_long_title_fails(service):
    """긴 제목 검증 - 비즈니스 로직"""
    with pytest.raises(ValueError, match="100자를 초과"):
        service.add_todo("x" * 101)


def test_get_stats(service):
    """통계 테스트"""
    service.add_todo("할일 1")
    service.add_todo("할일 2")
    service.complete_todo(1)
    
    stats = service.get_stats()
    
    assert stats["total"] == 2
    assert stats["completed"] == 1
    assert stats["pending"] == 1
    assert stats["completion_rate"] == 50.0


# 생각해볼 점:
#
# test_add_empty_todo_fails와 test_add_long_title_fails는
# 순수한 비즈니스 로직 테스트입니다.
# 
# 이 테스트들이 왜 DB가 필요한지 생각해보세요.
# → service.py가 db.py에 직접 의존하기 때문!
#
# 다음 단계에서 이 문제를 해결합니다.
