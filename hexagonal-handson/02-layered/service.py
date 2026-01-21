"""
비즈니스 레이어: 도메인 로직

문제점: db 모듈에 직접 의존 → 테스트 시 실제 DB 필요
"""

from db import (
    insert_todo,
    select_all_todos,
    select_todo_by_id,
    update_todo_completed,
    delete_todo_by_id,
)


class TodoService:
    """할일 서비스 - 비즈니스 로직 담당"""
    
    def add_todo(self, title: str) -> int:
        """할일 추가"""
        if not title.strip():
            raise ValueError("제목은 비어있을 수 없습니다")
        
        if len(title) > 100:
            raise ValueError("제목은 100자를 초과할 수 없습니다")
        
        # db 모듈 직접 호출 - 이것이 문제!
        return insert_todo(title.strip())
    
    def list_todos(self) -> list[dict]:
        """할일 목록 조회"""
        return select_all_todos()
    
    def get_todo(self, todo_id: int) -> dict | None:
        """할일 상세 조회"""
        return select_todo_by_id(todo_id)
    
    def complete_todo(self, todo_id: int) -> bool:
        """할일 완료 처리"""
        todo = select_todo_by_id(todo_id)
        if not todo:
            return False
        
        if todo["completed"]:
            # 이미 완료된 할일 - 비즈니스 규칙
            return True
        
        return update_todo_completed(todo_id, True)
    
    def delete_todo(self, todo_id: int) -> bool:
        """할일 삭제"""
        return delete_todo_by_id(todo_id)
    
    def get_stats(self) -> dict:
        """통계 조회 - 비즈니스 로직"""
        todos = select_all_todos()
        total = len(todos)
        completed = sum(1 for t in todos if t["completed"])
        
        return {
            "total": total,
            "completed": completed,
            "pending": total - completed,
            "completion_rate": (completed / total * 100) if total > 0 else 0
        }
