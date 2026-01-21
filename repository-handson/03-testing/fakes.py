"""
Fake Repository Implementations for Testing

These work like real repositories but store data in memory.
"""

from typing import Optional, List
from dataclasses import dataclass
from datetime import datetime


# ============================================================
# Domain Models
# ============================================================

@dataclass
class User:
    id: Optional[int] = None
    email: str = ""
    name: str = ""
    is_active: bool = True
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()


@dataclass
class Post:
    id: Optional[int] = None
    user_id: int = 0
    title: str = ""
    content: str = ""
    published: bool = False
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()


# ============================================================
# Fake User Repository
# ============================================================

class FakeUserRepository:
    """
    Fake implementation of UserRepository.
    
    Provides:
    - Working CRUD operations
    - Test helper methods
    - State inspection
    """
    
    def __init__(self):
        self._users: dict[int, User] = {}
        self._email_index: dict[str, int] = {}
        self._next_id = 1
    
    # --- Repository Methods ---
    
    def save(self, user: User) -> User:
        """Save user, auto-generating ID if needed"""
        if user.id is None:
            user.id = self._next_id
            self._next_id += 1
        
        self._users[user.id] = user
        self._email_index[user.email] = user.id
        return user
    
    def find_by_id(self, user_id: int) -> Optional[User]:
        """Find user by ID"""
        return self._users.get(user_id)
    
    def find_by_email(self, email: str) -> Optional[User]:
        """Find user by email"""
        user_id = self._email_index.get(email)
        return self._users.get(user_id) if user_id else None
    
    def find_all(self) -> List[User]:
        """Find all users"""
        return list(self._users.values())
    
    def find_active(self) -> List[User]:
        """Find active users only"""
        return [u for u in self._users.values() if u.is_active]
    
    def delete(self, user_id: int) -> bool:
        """Delete user by ID"""
        user = self._users.pop(user_id, None)
        if user:
            self._email_index.pop(user.email, None)
            return True
        return False
    
    # --- Test Helpers ---
    
    def add_user(self, user: User) -> User:
        """Alias for save - clearer intent in test setup"""
        return self.save(user)
    
    def add_users(self, *users: User) -> List[User]:
        """Add multiple users at once"""
        return [self.save(u) for u in users]
    
    def count(self) -> int:
        """Count total users"""
        return len(self._users)
    
    def count_active(self) -> int:
        """Count active users"""
        return sum(1 for u in self._users.values() if u.is_active)
    
    def clear(self) -> None:
        """Clear all data"""
        self._users.clear()
        self._email_index.clear()
        self._next_id = 1
    
    def has_user(self, email: str) -> bool:
        """Check if user with email exists"""
        return email in self._email_index


# ============================================================
# Fake Post Repository
# ============================================================

class FakePostRepository:
    """
    Fake implementation of PostRepository.
    """
    
    def __init__(self):
        self._posts: dict[int, Post] = {}
        self._next_id = 1
    
    # --- Repository Methods ---
    
    def save(self, post: Post) -> Post:
        """Save post"""
        if post.id is None:
            post.id = self._next_id
            self._next_id += 1
        
        self._posts[post.id] = post
        return post
    
    def find_by_id(self, post_id: int) -> Optional[Post]:
        """Find post by ID"""
        return self._posts.get(post_id)
    
    def find_by_user(self, user_id: int) -> List[Post]:
        """Find all posts by user"""
        return [p for p in self._posts.values() if p.user_id == user_id]
    
    def find_published(self) -> List[Post]:
        """Find published posts"""
        return [p for p in self._posts.values() if p.published]
    
    def find_drafts(self, user_id: int) -> List[Post]:
        """Find user's draft posts"""
        return [p for p in self._posts.values() 
                if p.user_id == user_id and not p.published]
    
    def delete(self, post_id: int) -> bool:
        """Delete post"""
        return self._posts.pop(post_id, None) is not None
    
    # --- Test Helpers ---
    
    def add_post(self, post: Post) -> Post:
        """Alias for save"""
        return self.save(post)
    
    def count(self) -> int:
        """Count total posts"""
        return len(self._posts)
    
    def count_published(self) -> int:
        """Count published posts"""
        return sum(1 for p in self._posts.values() if p.published)
    
    def clear(self) -> None:
        """Clear all data"""
        self._posts.clear()
        self._next_id = 1
