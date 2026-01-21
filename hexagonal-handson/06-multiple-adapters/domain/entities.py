"""Domain Entity - Pure Python, ZERO dependencies"""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Todo:
    """Todo domain entity"""
    id: int | None
    title: str
    completed: bool = False
    created_at: datetime = field(default_factory=datetime.now)
    
    def complete(self) -> None:
        self.completed = True
    
    def is_overdue(self, days: int = 7) -> bool:
        if self.completed:
            return False
        age = (datetime.now() - self.created_at).days
        return age > days
    
    def __str__(self) -> str:
        status = "[x]" if self.completed else "[ ]"
        return f"{status} {self.title}"
