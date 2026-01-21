"""
Domain Entity - Pure Python, ZERO framework dependencies

This is the heart of hexagonal architecture: the domain knows nothing
about databases, web frameworks, or external systems.
"""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Todo:
    """Todo domain entity with business logic
    
    Notice: No SQLite, no external imports - just pure Python!
    """
    id: int | None
    title: str
    completed: bool = False
    created_at: datetime = field(default_factory=datetime.now)
    
    def complete(self) -> None:
        """Mark todo as completed - domain logic"""
        self.completed = True
    
    def uncomplete(self) -> None:
        """Mark todo as not completed - domain logic"""
        self.completed = False
    
    def is_overdue(self, days: int = 7) -> bool:
        """Check if this is an old incomplete todo - domain logic
        
        Business rule: A todo is considered overdue if it's incomplete
        and older than the specified number of days.
        """
        if self.completed:
            return False
        age = (datetime.now() - self.created_at).days
        return age > days
    
    def validate(self) -> None:
        """Validate todo - domain rules
        
        Raises:
            ValueError: If validation fails
        """
        if not self.title.strip():
            raise ValueError("Title cannot be empty")
        
        if len(self.title) > 100:
            raise ValueError("Title cannot exceed 100 characters")
    
    def __str__(self) -> str:
        status = "[x]" if self.completed else "[ ]"
        return f"{status} {self.title}"
