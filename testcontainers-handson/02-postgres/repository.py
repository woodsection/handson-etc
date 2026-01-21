"""Repository Pattern with SQLAlchemy"""

from typing import List, Optional, Protocol
from sqlalchemy import select
from sqlalchemy.orm import Session
from models import User, Post


class UserRepositoryProtocol(Protocol):
    """Interface for User repository"""
    
    def get_by_id(self, user_id: int) -> Optional[User]: ...
    def get_by_email(self, email: str) -> Optional[User]: ...
    def list_all(self) -> List[User]: ...
    def create(self, user: User) -> User: ...
    def delete(self, user: User) -> None: ...


class UserRepository:
    """SQLAlchemy implementation of User repository"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return self.session.get(User, user_id)
    
    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        stmt = select(User).where(User.email == email)
        return self.session.execute(stmt).scalar_one_or_none()
    
    def list_all(self) -> List[User]:
        """List all users"""
        stmt = select(User).order_by(User.created_at.desc())
        return list(self.session.execute(stmt).scalars().all())
    
    def create(self, user: User) -> User:
        """Create a new user"""
        self.session.add(user)
        self.session.flush()  # Get the ID
        return user
    
    def delete(self, user: User) -> None:
        """Delete a user"""
        self.session.delete(user)
        self.session.flush()


class PostRepository:
    """SQLAlchemy implementation of Post repository"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def get_by_id(self, post_id: int) -> Optional[Post]:
        """Get post by ID"""
        return self.session.get(Post, post_id)
    
    def list_by_author(self, author_id: int) -> List[Post]:
        """List posts by author"""
        stmt = select(Post).where(Post.author_id == author_id).order_by(Post.created_at.desc())
        return list(self.session.execute(stmt).scalars().all())
    
    def list_published(self) -> List[Post]:
        """List published posts"""
        stmt = select(Post).where(Post.published == True).order_by(Post.created_at.desc())
        return list(self.session.execute(stmt).scalars().all())
    
    def create(self, post: Post) -> Post:
        """Create a new post"""
        self.session.add(post)
        self.session.flush()
        return post
    
    def publish(self, post: Post) -> Post:
        """Publish a post"""
        post.published = True
        self.session.flush()
        return post
    
    def delete(self, post: Post) -> None:
        """Delete a post"""
        self.session.delete(post)
        self.session.flush()
