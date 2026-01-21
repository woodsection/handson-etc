"""
Port 정의 - 도메인이 필요로 하는 인터페이스

Protocol을 사용하여 구현체에 대한 의존 없이 인터페이스만 정의
"""

from typing import Protocol
from .entities import Todo


class TodoRepository(Protocol):
    """할일 저장소 Port
    
    도메인이 "나는 이런 기능이 필요해"라고 선언하는 것.
    실제 구현은 Adapter가 담당.
    """
    
    def save(self, todo: Todo) -> Todo:
        """할일 저장 (생성 또는 수정)"""
        ...
    
    def find_by_id(self, todo_id: int) -> Todo | None:
        """ID로 할일 조회"""
        ...
    
    def find_all(self) -> list[Todo]:
        """모든 할일 조회"""
        ...
    
    def delete(self, todo_id: int) -> bool:
        """할일 삭제"""
        ...


# 확장 예시: 다른 Port들
class TodoNotifier(Protocol):
    """알림 발송 Port (확장 예시)"""
    
    def notify_completed(self, todo: Todo) -> None:
        """할일 완료 알림"""
        ...
