"""
Async Repository Example

Demonstrates async repository usage with SQLite (for simplicity).
In production, you'd use PostgreSQL with asyncpg.
"""

import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from models import Base, User, Post
from async_repository import (
    SQLAlchemyUserRepository,
    SQLAlchemyPostRepository,
    AsyncBlogService,
)


async def main():
    print("=" * 60)
    print("Async Repository Pattern Demo")
    print("=" * 60)
    
    # Create async engine (using aiosqlite for demo)
    # In production: "postgresql+asyncpg://user:pass@host/db"
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False
    )
    
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create session factory
    async_session = async_sessionmaker(engine, expire_on_commit=False)
    
    # Use session
    async with async_session() as session:
        # Create repositories
        user_repo = SQLAlchemyUserRepository(session)
        post_repo = SQLAlchemyPostRepository(session)
        
        # Create service
        service = AsyncBlogService(user_repo, post_repo)
        
        print("\n1. Register users:")
        alice = await service.register_user("alice@example.com", "Alice")
        bob = await service.register_user("bob@example.com", "Bob")
        print(f"   Created: {alice}")
        print(f"   Created: {bob}")
        
        print("\n2. Create posts:")
        post1 = await service.create_draft(alice.id, "First Post", "Hello World!")
        post2 = await service.create_draft(alice.id, "Second Post", "More content")
        post3 = await service.create_draft(bob.id, "Bob's Post", "Bob says hi")
        print(f"   Created: {post1}")
        print(f"   Created: {post2}")
        print(f"   Created: {post3}")
        
        print("\n3. Publish some posts:")
        await service.publish_post(post1.id)
        await service.publish_post(post3.id)
        print(f"   Published: {post1.title}")
        print(f"   Published: {post3.title}")
        
        print("\n4. Query repositories:")
        all_users = await user_repo.find_all()
        print(f"   Total users: {len(all_users)}")
        
        published = await post_repo.find_published()
        print(f"   Published posts: {len(published)}")
        
        alice_posts = await post_repo.find_by_author(alice.id)
        print(f"   Alice's posts: {len(alice_posts)}")
        
        print("\n5. Get user feed:")
        feed = await service.get_user_feed(alice.id)
        print(f"   Alice's feed: {feed}")
        
        # Commit all changes
        await session.commit()
        
        print("\n6. Demonstrate error handling:")
        try:
            await service.register_user("alice@example.com", "Duplicate")
        except ValueError as e:
            print(f"   Expected error: {e}")
    
    # Cleanup
    await engine.dispose()
    
    print("\n" + "=" * 60)
    print("Done!")


if __name__ == "__main__":
    asyncio.run(main())
