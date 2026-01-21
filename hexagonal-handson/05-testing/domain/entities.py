"""
Domain Entity - Pure Python, ZERO framework dependencies
(Copied from 04-ports-adapters for standalone execution)
"""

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
        """Mark as completed - domain logic"""
        self.completed = True
    
    def is_overdue(self, days: int = 7) -> bool:
        """Check if overdue - domain logic"""
        if self.completed:
            return False
        age = (datetime.now() - self.created_at).days
        return age > days
