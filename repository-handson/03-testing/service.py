"""
Services to Test

These services use repository interfaces (Protocols).
"""

from typing import Protocol, Optional, List
from dataclasses import dataclass
from datetime import datetime


# ============================================================
# Repository Protocols
# ============================================================

@dataclass
class User:
    id: Optional[int] = None
    email: str = ""
    name: str = ""
    is_active: bool = True
    created_at: datetime = None


@dataclass
class Post:
    id: Optional[int] = None
    user_id: int = 0
    title: str = ""
    content: str = ""
    published: bool = False
    created_at: datetime = None


class UserRepository(Protocol):
    def save(self, user: User) -> User: ...
    def find_by_id(self, user_id: int) -> Optional[User]: ...
    def find_by_email(self, email: str) -> Optional[User]: ...
    def find_all(self) -> List[User]: ...
    def delete(self, user_id: int) -> bool: ...


class PostRepository(Protocol):
    def save(self, post: Post) -> Post: ...
    def find_by_id(self, post_id: int) -> Optional[Post]: ...
    def find_by_user(self, user_id: int) -> List[Post]: ...
    def find_published(self) -> List[Post]: ...
    def delete(self, post_id: int) -> bool: ...


# ============================================================
# Services
# ============================================================

class UserService:
    """Service for user management"""
    
    def __init__(self, user_repo: UserRepository):
        self._repo = user_repo
    
    def register(self, email: str, name: str) -> User:
        """Register a new user"""
        
        # Validate email format
        if "@" not in email:
            raise ValueError("Invalid email format")
        
        # Check if email already exists
        existing = self._repo.find_by_email(email)
        if existing:
            raise ValueError(f"Email {email} already registered")
        
        # Create and save user
        user = User(email=email, name=name)
        return self._repo.save(user)
    
    def get_user(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return self._repo.find_by_id(user_id)
    
    def deactivate(self, user_id: int) -> bool:
        """Deactivate a user"""
        user = self._repo.find_by_id(user_id)
        if not user:
            return False
        
        user.is_active = False
        self._repo.save(user)
        return True
    
    def delete_user(self, user_id: int) -> bool:
        """Delete a user"""
        return self._repo.delete(user_id)


class BlogService:
    """Service for blog post management"""
    
    def __init__(self, user_repo: UserRepository, post_repo: PostRepository):
        self._users = user_repo
        self._posts = post_repo
    
    def create_draft(self, user_id: int, title: str, content: str) -> Post:
        """Create a draft post"""
        
        # Verify user exists and is active
        user = self._users.find_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        if not user.is_active:
            raise ValueError("User account is inactive")
        
        # Create draft
        post = Post(user_id=user_id, title=title, content=content, published=False)
        return self._posts.save(post)
    
    def publish(self, post_id: int) -> Post:
        """Publish a draft post"""
        
        post = self._posts.find_by_id(post_id)
        if not post:
            raise ValueError("Post not found")
        
        if post.published:
            raise ValueError("Post is already published")
        
        post.published = True
        return self._posts.save(post)
    
    def get_published_posts(self) -> List[Post]:
        """Get all published posts"""
        return self._posts.find_published()
    
    def get_user_posts(self, user_id: int) -> List[Post]:
        """Get all posts by a user"""
        return self._posts.find_by_user(user_id)
    
    def delete_post(self, post_id: int, user_id: int) -> bool:
        """Delete a post (only owner can delete)"""
        
        post = self._posts.find_by_id(post_id)
        if not post:
            return False
        
        if post.user_id != user_id:
            raise ValueError("Cannot delete another user's post")
        
        return self._posts.delete(post_id)
