"""
Service 테스트 - DB 없이 빠르게!

실행: pytest test_service.py -v
"""

import pytest
from datetime import datetime, timedelta
from domain.entities import Todo
from domain.service import TodoService
from adapters.inmemory_repository import InMemoryTodoRepository


@pytest.fixture
def repository():
    """테스트용 InMemory Repository"""
    return InMemoryTodoRepository()


@pytest.fixture
def service(repository):
    """테스트용 Service"""
    return TodoService(repository)


# === 비즈니스 로직 테스트 (DB 없이!) ===

def test_create_todo(service):
    """할일 생성 - DB 없이 순수 로직 테스트"""
    todo = service.create_todo("테스트 할일")
    
    assert todo.id == 1
    assert todo.title == "테스트 할일"
    assert todo.completed is False


def test_create_todo_strips_whitespace(service):
    """제목 공백 제거 테스트"""
    todo = service.create_todo("  할일  ")
    assert todo.title == "할일"


def test_create_empty_todo_fails(service):
    """빈 제목 검증"""
    with pytest.raises(ValueError, match="비어있을 수 없습니다"):
        service.create_todo("   ")


def test_create_long_title_fails(service):
    """긴 제목 검증"""
    with pytest.raises(ValueError, match="100자를 초과"):
        service.create_todo("x" * 101)


def test_complete_todo(service):
    """할일 완료 처리"""
    todo = service.create_todo("완료할 할일")
    
    completed = service.complete_todo(todo.id)
    
    assert completed is not None
    assert completed.completed is True


def test_complete_nonexistent_todo(service):
    """존재하지 않는 할일 완료 시도"""
    result = service.complete_todo(999)
    assert result is None


def test_complete_already_completed_todo(service, repository):
    """이미 완료된 할일 다시 완료"""
    todo = Todo(id=1, title="이미 완료", completed=True)
    repository.save(todo)
    
    result = service.complete_todo(1)
    
    assert result is not None
    assert result.completed is True


def test_get_stats(service):
    """통계 테스트"""
    service.create_todo("할일 1")
    service.create_todo("할일 2")
    service.create_todo("할일 3")
    service.complete_todo(1)
    
    stats = service.get_stats()
    
    assert stats["total"] == 3
    assert stats["completed"] == 1
    assert stats["pending"] == 2
    assert stats["completion_rate"] == pytest.approx(33.33, rel=0.1)


def test_get_stats_empty(service):
    """빈 목록 통계"""
    stats = service.get_stats()
    
    assert stats["total"] == 0
    assert stats["completion_rate"] == 0


def test_overdue_detection(service, repository):
    """오래된 할일 감지"""
    # 8일 전에 생성된 미완료 할일
    old_todo = Todo(
        id=1,
        title="오래된 할일",
        completed=False,
        created_at=datetime.now() - timedelta(days=8)
    )
    repository.save(old_todo)
    
    # 오늘 생성된 할일
    service.create_todo("새 할일")
    
    stats = service.get_stats()
    
    assert stats["overdue"] == 1


# === 테스트 속도 비교 ===
# 
# InMemory Repository: 모든 테스트 < 0.1초
# SQLite Repository: 테스트당 ~0.05초 (DB I/O)
#
# 테스트가 100개라면?
# - InMemory: ~0.5초
# - SQLite: ~5초
#
# 테스트가 빠르면 더 자주 실행하게 됩니다!
