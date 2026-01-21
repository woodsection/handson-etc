"""
Async Repository Implementation

Using SQLAlchemy 2.0 async features with Protocol interfaces.
"""

from typing import Protocol, Optional, List, TypeVar, Generic
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from models import User, Post


# ============================================================
# Repository Protocols (Interfaces)
# ============================================================

class AsyncUserRepository(Protocol):
    """Async user repository interface"""
    
    async def save(self, user: User) -> User: ...
    async def find_by_id(self, user_id: int) -> Optional[User]: ...
    async def find_by_email(self, email: str) -> Optional[User]: ...
    async def find_all(self) -> List[User]: ...
    async def find_active(self) -> List[User]: ...
    async def delete(self, user_id: int) -> bool: ...
    async def exists(self, user_id: int) -> bool: ...


class AsyncPostRepository(Protocol):
    """Async post repository interface"""
    
    async def save(self, post: Post) -> Post: ...
    async def find_by_id(self, post_id: int) -> Optional[Post]: ...
    async def find_by_author(self, author_id: int) -> List[Post]: ...
    async def find_published(self) -> List[Post]: ...
    async def delete(self, post_id: int) -> bool: ...


# ============================================================
# SQLAlchemy Implementations
# ============================================================

class SQLAlchemyUserRepository:
    """
    SQLAlchemy async implementation of UserRepository.
    
    Uses AsyncSession for all database operations.
    """
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def save(self, user: User) -> User:
        """Save user (insert or update)"""
        self.session.add(user)
        await self.session.flush()
        await self.session.refresh(user)
        return user
    
    async def find_by_id(self, user_id: int) -> Optional[User]:
        """Find user by ID"""
        return await self.session.get(User, user_id)
    
    async def find_by_email(self, email: str) -> Optional[User]:
        """Find user by email"""
        stmt = select(User).where(User.email == email)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def find_all(self) -> List[User]:
        """Find all users"""
        stmt = select(User).order_by(User.created_at.desc())
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def find_active(self) -> List[User]:
        """Find active users only"""
        stmt = select(User).where(User.is_active == True).order_by(User.created_at.desc())
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def delete(self, user_id: int) -> bool:
        """Delete user by ID"""
        user = await self.find_by_id(user_id)
        if user:
            await self.session.delete(user)
            await self.session.flush()
            return True
        return False
    
    async def exists(self, user_id: int) -> bool:
        """Check if user exists"""
        user = await self.find_by_id(user_id)
        return user is not None
    
    async def count(self) -> int:
        """Count all users"""
        from sqlalchemy import func
        stmt = select(func.count()).select_from(User)
        result = await self.session.execute(stmt)
        return result.scalar_one()


class SQLAlchemyPostRepository:
    """
    SQLAlchemy async implementation of PostRepository.
    """
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def save(self, post: Post) -> Post:
        """Save post"""
        self.session.add(post)
        await self.session.flush()
        await self.session.refresh(post)
        return post
    
    async def find_by_id(self, post_id: int) -> Optional[Post]:
        """Find post by ID"""
        return await self.session.get(Post, post_id)
    
    async def find_by_author(self, author_id: int) -> List[Post]:
        """Find all posts by author"""
        stmt = (
            select(Post)
            .where(Post.author_id == author_id)
            .order_by(Post.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def find_published(self) -> List[Post]:
        """Find published posts"""
        stmt = (
            select(Post)
            .where(Post.published == True)
            .order_by(Post.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def find_drafts(self, author_id: int) -> List[Post]:
        """Find author's drafts"""
        stmt = (
            select(Post)
            .where(Post.author_id == author_id)
            .where(Post.published == False)
            .order_by(Post.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def delete(self, post_id: int) -> bool:
        """Delete post by ID"""
        post = await self.find_by_id(post_id)
        if post:
            await self.session.delete(post)
            await self.session.flush()
            return True
        return False
    
    async def publish(self, post_id: int) -> Optional[Post]:
        """Publish a post"""
        post = await self.find_by_id(post_id)
        if post:
            post.published = True
            await self.session.flush()
            return post
        return None


# ============================================================
# Async Service Layer
# ============================================================

class AsyncBlogService:
    """
    Async service using async repositories.
    
    Demonstrates how services work with async repos.
    """
    
    def __init__(
        self,
        user_repo: AsyncUserRepository,
        post_repo: AsyncPostRepository
    ):
        self.users = user_repo
        self.posts = post_repo
    
    async def register_user(self, email: str, name: str) -> User:
        """Register a new user"""
        existing = await self.users.find_by_email(email)
        if existing:
            raise ValueError(f"Email {email} already registered")
        
        user = User(email=email, name=name)
        return await self.users.save(user)
    
    async def create_draft(self, user_id: int, title: str, content: str) -> Post:
        """Create a draft post"""
        user = await self.users.find_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        if not user.is_active:
            raise ValueError("User is inactive")
        
        post = Post(author_id=user_id, title=title, content=content, published=False)
        return await self.posts.save(post)
    
    async def publish_post(self, post_id: int) -> Post:
        """Publish a post"""
        post = await self.posts.publish(post_id)
        if not post:
            raise ValueError("Post not found")
        return post
    
    async def get_user_feed(self, user_id: int) -> dict:
        """Get user's posts summary"""
        user = await self.users.find_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        posts = await self.posts.find_by_author(user_id)
        published = [p for p in posts if p.published]
        drafts = [p for p in posts if not p.published]
        
        return {
            "user": user.name,
            "total_posts": len(posts),
            "published": len(published),
            "drafts": len(drafts),
        }
