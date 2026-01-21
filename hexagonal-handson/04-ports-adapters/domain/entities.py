"""
도메인 엔티티 - 순수 Python, 프레임워크 의존성 ZERO
"""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Todo:
    """할일 도메인 엔티티"""
    id: int | None
    title: str
    completed: bool = False
    created_at: datetime = field(default_factory=datetime.now)
    
    def complete(self) -> None:
        """할일 완료 처리 - 도메인 로직"""
        self.completed = True
    
    def is_overdue(self, days: int = 7) -> bool:
        """오래된 미완료 할일인지 확인 - 도메인 로직"""
        if self.completed:
            return False
        age = (datetime.now() - self.created_at).days
        return age > days
