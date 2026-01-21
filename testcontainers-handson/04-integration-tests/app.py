"""
Application Service with Database + Cache

Demonstrates a realistic service that:
- Uses PostgreSQL for persistence
- Uses Redis for caching
- Has proper separation of concerns
"""

import json
from dataclasses import dataclass, asdict
from typing import List, Optional, Protocol
from datetime import datetime

from sqlalchemy import String, DateTime, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session
from redis import Redis


# --- Domain Models ---

@dataclass
class UserDTO:
    """User data transfer object"""
    id: int
    email: str
    name: str
    created_at: datetime
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "email": self.email,
            "name": self.name,
            "created_at": self.created_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "UserDTO":
        return cls(
            id=data["id"],
            email=data["email"],
            name=data["name"],
            created_at=datetime.fromisoformat(data["created_at"])
        )


# --- Database Layer ---

class Base(DeclarativeBase):
    pass


class UserModel(Base):
    """SQLAlchemy User model"""
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    
    def to_dto(self) -> UserDTO:
        return UserDTO(
            id=self.id,
            email=self.email,
            name=self.name,
            created_at=self.created_at
        )


class UserRepository:
    """Database repository for users"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def get_by_id(self, user_id: int) -> Optional[UserModel]:
        return self.session.get(UserModel, user_id)
    
    def get_by_email(self, email: str) -> Optional[UserModel]:
        stmt = select(UserModel).where(UserModel.email == email)
        return self.session.execute(stmt).scalar_one_or_none()
    
    def list_all(self, limit: int = 100) -> List[UserModel]:
        stmt = select(UserModel).order_by(UserModel.created_at.desc()).limit(limit)
        return list(self.session.execute(stmt).scalars().all())
    
    def create(self, email: str, name: str) -> UserModel:
        user = UserModel(email=email, name=name)
        self.session.add(user)
        self.session.flush()
        return user
    
    def update(self, user: UserModel, name: str) -> UserModel:
        user.name = name
        self.session.flush()
        return user
    
    def delete(self, user: UserModel) -> None:
        self.session.delete(user)
        self.session.flush()


# --- Cache Layer ---

class CacheProtocol(Protocol):
    """Cache interface"""
    def get(self, key: str) -> Optional[str]: ...
    def set(self, key: str, value: str, ttl: Optional[int] = None) -> None: ...
    def delete(self, key: str) -> None: ...


class RedisCache:
    """Redis-backed cache"""
    
    def __init__(self, client: Redis, prefix: str = "app"):
        self.client = client
        self.prefix = prefix
    
    def _key(self, key: str) -> str:
        return f"{self.prefix}:{key}"
    
    def get(self, key: str) -> Optional[str]:
        result = self.client.get(self._key(key))
        return result.decode() if result else None
    
    def set(self, key: str, value: str, ttl: Optional[int] = None) -> None:
        if ttl:
            self.client.setex(self._key(key), ttl, value)
        else:
            self.client.set(self._key(key), value)
    
    def delete(self, key: str) -> None:
        self.client.delete(self._key(key))


# --- Application Service ---

class UserService:
    """
    Application service that coordinates database and cache.
    
    Implements caching strategy:
    - Cache user by ID for fast lookups
    - Invalidate cache on update/delete
    """
    
    CACHE_TTL = 3600  # 1 hour
    
    def __init__(self, repository: UserRepository, cache: RedisCache):
        self.repository = repository
        self.cache = cache
    
    def _cache_key(self, user_id: int) -> str:
        return f"user:{user_id}"
    
    def get_user(self, user_id: int) -> Optional[UserDTO]:
        """Get user by ID with caching"""
        cache_key = self._cache_key(user_id)
        
        # Try cache first
        cached = self.cache.get(cache_key)
        if cached:
            return UserDTO.from_dict(json.loads(cached))
        
        # Cache miss - fetch from database
        user = self.repository.get_by_id(user_id)
        if user is None:
            return None
        
        dto = user.to_dto()
        
        # Store in cache
        self.cache.set(cache_key, json.dumps(dto.to_dict()), self.CACHE_TTL)
        
        return dto
    
    def get_user_by_email(self, email: str) -> Optional[UserDTO]:
        """Get user by email (not cached - email lookups are less common)"""
        user = self.repository.get_by_email(email)
        return user.to_dto() if user else None
    
    def list_users(self, limit: int = 100) -> List[UserDTO]:
        """List all users (not cached - list changes frequently)"""
        users = self.repository.list_all(limit)
        return [u.to_dto() for u in users]
    
    def create_user(self, email: str, name: str) -> UserDTO:
        """Create a new user"""
        user = self.repository.create(email, name)
        dto = user.to_dto()
        
        # Pre-populate cache
        self.cache.set(
            self._cache_key(user.id),
            json.dumps(dto.to_dict()),
            self.CACHE_TTL
        )
        
        return dto
    
    def update_user(self, user_id: int, name: str) -> Optional[UserDTO]:
        """Update user name"""
        user = self.repository.get_by_id(user_id)
        if user is None:
            return None
        
        updated = self.repository.update(user, name)
        dto = updated.to_dto()
        
        # Invalidate cache (will be re-populated on next read)
        self.cache.delete(self._cache_key(user_id))
        
        return dto
    
    def delete_user(self, user_id: int) -> bool:
        """Delete a user"""
        user = self.repository.get_by_id(user_id)
        if user is None:
            return False
        
        self.repository.delete(user)
        
        # Invalidate cache
        self.cache.delete(self._cache_key(user_id))
        
        return True
