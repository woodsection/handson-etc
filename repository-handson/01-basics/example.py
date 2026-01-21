"""Repository Pattern Basics"""

from dataclasses import dataclass
from typing import Protocol


# Domain Entity
@dataclass
class User:
    id: int | None
    name: str
    email: str


# Repository Protocol
class UserRepository(Protocol):
    """What operations we need for Users"""
    
    def save(self, user: User) -> User: ...
    def find_by_id(self, user_id: int) -> User | None: ...
    def find_by_email(self, email: str) -> User | None: ...
    def find_all(self) -> list[User]: ...
    def delete(self, user_id: int) -> bool: ...


# In-Memory Implementation (for testing/development)
class InMemoryUserRepository:
    def __init__(self):
        self._users: dict[int, User] = {}
        self._next_id = 1
    
    def save(self, user: User) -> User:
        if user.id is None:
            user.id = self._next_id
            self._next_id += 1
        self._users[user.id] = user
        return user
    
    def find_by_id(self, user_id: int) -> User | None:
        return self._users.get(user_id)
    
    def find_by_email(self, email: str) -> User | None:
        for user in self._users.values():
            if user.email == email:
                return user
        return None
    
    def find_all(self) -> list[User]:
        return list(self._users.values())
    
    def delete(self, user_id: int) -> bool:
        if user_id in self._users:
            del self._users[user_id]
            return True
        return False


# Service uses the Repository
class UserService:
    """Business logic - doesn't know about storage"""
    
    def __init__(self, repository: UserRepository):
        self._repo = repository
    
    def register_user(self, name: str, email: str) -> User:
        # Business rule: email must be unique
        if self._repo.find_by_email(email):
            raise ValueError(f"Email {email} already registered")
        
        user = User(id=None, name=name, email=email)
        return self._repo.save(user)
    
    def get_user(self, user_id: int) -> User | None:
        return self._repo.find_by_id(user_id)


def main():
    # Create repository and service
    repo = InMemoryUserRepository()
    service = UserService(repo)
    
    # Use the service
    user1 = service.register_user("Alice", "alice@example.com")
    print(f"Created: {user1}")
    
    user2 = service.register_user("Bob", "bob@example.com")
    print(f"Created: {user2}")
    
    # Try duplicate email
    try:
        service.register_user("Alice Clone", "alice@example.com")
    except ValueError as e:
        print(f"Error (expected): {e}")
    
    # Retrieve user
    found = service.get_user(1)
    print(f"Found user 1: {found}")


if __name__ == "__main__":
    main()
