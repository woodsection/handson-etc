"""
Port definitions - interfaces the domain needs
(Copied from 04-ports-adapters for standalone execution)
"""

from typing import Protocol
from .entities import Todo


class TodoRepository(Protocol):
    """Todo repository port - what the domain needs"""
    
    def save(self, todo: Todo) -> Todo:
        """Save todo (create or update)"""
        ...
    
    def find_by_id(self, todo_id: int) -> Todo | None:
        """Find by ID"""
        ...
    
    def find_all(self) -> list[Todo]:
        """Find all todos"""
        ...
    
    def delete(self, todo_id: int) -> bool:
        """Delete todo"""
        ...
