"""
도메인 서비스 - 순수 비즈니스 로직

외부 의존성 없음! Repository는 Protocol로만 알고 있음.
"""

from datetime import datetime
from .entities import Todo
from .ports import TodoRepository


class TodoService:
    """할일 서비스 - 비즈니스 로직 담당"""
    
    def __init__(self, repository: TodoRepository):
        """
        의존성 주입: 구체 클래스가 아닌 Protocol을 받음!
        
        Args:
            repository: TodoRepository Protocol을 구현한 어떤 것이든 OK
        """
        self._repo = repository
    
    def create_todo(self, title: str) -> Todo:
        """할일 생성"""
        # 비즈니스 규칙: 제목 검증
        if not title.strip():
            raise ValueError("제목은 비어있을 수 없습니다")
        
        if len(title) > 100:
            raise ValueError("제목은 100자를 초과할 수 없습니다")
        
        todo = Todo(
            id=None,
            title=title.strip(),
            completed=False,
            created_at=datetime.now()
        )
        
        return self._repo.save(todo)
    
    def get_todo(self, todo_id: int) -> Todo | None:
        """할일 조회"""
        return self._repo.find_by_id(todo_id)
    
    def list_todos(self) -> list[Todo]:
        """할일 목록"""
        return self._repo.find_all()
    
    def complete_todo(self, todo_id: int) -> Todo | None:
        """할일 완료 처리"""
        todo = self._repo.find_by_id(todo_id)
        if not todo:
            return None
        
        # 이미 완료된 경우
        if todo.completed:
            return todo
        
        # 도메인 로직 실행
        todo.complete()
        
        return self._repo.save(todo)
    
    def delete_todo(self, todo_id: int) -> bool:
        """할일 삭제"""
        return self._repo.delete(todo_id)
    
    def get_stats(self) -> dict:
        """통계 - 순수 비즈니스 로직"""
        todos = self._repo.find_all()
        total = len(todos)
        completed = sum(1 for t in todos if t.completed)
        overdue = sum(1 for t in todos if t.is_overdue())
        
        return {
            "total": total,
            "completed": completed,
            "pending": total - completed,
            "overdue": overdue,
            "completion_rate": (completed / total * 100) if total > 0 else 0
        }
