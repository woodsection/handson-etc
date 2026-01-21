"""
Async Repository Tests

Using pytest-asyncio for async test support.
"""

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from models import Base, User, Post
from async_repository import (
    SQLAlchemyUserRepository,
    SQLAlchemyPostRepository,
    AsyncBlogService,
)


# ============================================================
# Fixtures
# ============================================================

@pytest_asyncio.fixture(scope="function")
async def engine():
    """Create async engine for each test"""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False
    )
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    await engine.dispose()


@pytest_asyncio.fixture
async def session(engine):
    """Create session for each test"""
    async_session = async_sessionmaker(engine, expire_on_commit=False)
    
    async with async_session() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def user_repo(session):
    """User repository"""
    return SQLAlchemyUserRepository(session)


@pytest_asyncio.fixture
async def post_repo(session):
    """Post repository"""
    return SQLAlchemyPostRepository(session)


@pytest_asyncio.fixture
async def blog_service(user_repo, post_repo):
    """Blog service"""
    return AsyncBlogService(user_repo, post_repo)


@pytest_asyncio.fixture
async def sample_user(user_repo):
    """Pre-created user"""
    user = User(email="sample@example.com", name="Sample User")
    return await user_repo.save(user)


# ============================================================
# User Repository Tests
# ============================================================

class TestAsyncUserRepository:
    """Test async user repository"""
    
    @pytest.mark.asyncio
    async def test_save_user(self, user_repo):
        """Should save user with auto-generated ID"""
        user = User(email="test@example.com", name="Test User")
        
        saved = await user_repo.save(user)
        
        assert saved.id is not None
        assert saved.email == "test@example.com"
    
    @pytest.mark.asyncio
    async def test_find_by_id(self, user_repo, sample_user):
        """Should find user by ID"""
        found = await user_repo.find_by_id(sample_user.id)
        
        assert found is not None
        assert found.id == sample_user.id
    
    @pytest.mark.asyncio
    async def test_find_by_id_not_found(self, user_repo):
        """Should return None for missing user"""
        found = await user_repo.find_by_id(9999)
        
        assert found is None
    
    @pytest.mark.asyncio
    async def test_find_by_email(self, user_repo, sample_user):
        """Should find user by email"""
        found = await user_repo.find_by_email("sample@example.com")
        
        assert found is not None
        assert found.id == sample_user.id
    
    @pytest.mark.asyncio
    async def test_find_all(self, user_repo):
        """Should find all users"""
        await user_repo.save(User(email="a@example.com", name="A"))
        await user_repo.save(User(email="b@example.com", name="B"))
        
        users = await user_repo.find_all()
        
        assert len(users) == 2
    
    @pytest.mark.asyncio
    async def test_find_active(self, user_repo):
        """Should find only active users"""
        await user_repo.save(User(email="active@example.com", name="Active", is_active=True))
        await user_repo.save(User(email="inactive@example.com", name="Inactive", is_active=False))
        
        users = await user_repo.find_active()
        
        assert len(users) == 1
        assert users[0].is_active is True
    
    @pytest.mark.asyncio
    async def test_delete(self, user_repo, sample_user):
        """Should delete user"""
        result = await user_repo.delete(sample_user.id)
        
        assert result is True
        
        found = await user_repo.find_by_id(sample_user.id)
        assert found is None
    
    @pytest.mark.asyncio
    async def test_delete_not_found(self, user_repo):
        """Should return False for missing user"""
        result = await user_repo.delete(9999)
        
        assert result is False
    
    @pytest.mark.asyncio
    async def test_exists(self, user_repo, sample_user):
        """Should check existence"""
        assert await user_repo.exists(sample_user.id) is True
        assert await user_repo.exists(9999) is False
    
    @pytest.mark.asyncio
    async def test_count(self, user_repo):
        """Should count users"""
        assert await user_repo.count() == 0
        
        await user_repo.save(User(email="a@example.com", name="A"))
        await user_repo.save(User(email="b@example.com", name="B"))
        
        assert await user_repo.count() == 2


# ============================================================
# Post Repository Tests
# ============================================================

class TestAsyncPostRepository:
    """Test async post repository"""
    
    @pytest_asyncio.fixture
    async def author(self, user_repo):
        """Author for posts"""
        return await user_repo.save(User(email="author@example.com", name="Author"))
    
    @pytest.mark.asyncio
    async def test_save_post(self, post_repo, author):
        """Should save post"""
        post = Post(author_id=author.id, title="Test", content="Content")
        
        saved = await post_repo.save(post)
        
        assert saved.id is not None
        assert saved.published is False
    
    @pytest.mark.asyncio
    async def test_find_by_id(self, post_repo, author):
        """Should find post by ID"""
        post = await post_repo.save(Post(author_id=author.id, title="Find Me", content="..."))
        
        found = await post_repo.find_by_id(post.id)
        
        assert found is not None
        assert found.title == "Find Me"
    
    @pytest.mark.asyncio
    async def test_find_by_author(self, post_repo, user_repo, author):
        """Should find posts by author"""
        other = await user_repo.save(User(email="other@example.com", name="Other"))
        
        await post_repo.save(Post(author_id=author.id, title="Author's Post", content="..."))
        await post_repo.save(Post(author_id=other.id, title="Other's Post", content="..."))
        
        posts = await post_repo.find_by_author(author.id)
        
        assert len(posts) == 1
        assert posts[0].title == "Author's Post"
    
    @pytest.mark.asyncio
    async def test_find_published(self, post_repo, author):
        """Should find published posts"""
        draft = await post_repo.save(Post(author_id=author.id, title="Draft", content="...", published=False))
        pub = await post_repo.save(Post(author_id=author.id, title="Published", content="...", published=True))
        
        posts = await post_repo.find_published()
        
        assert len(posts) == 1
        assert posts[0].title == "Published"
    
    @pytest.mark.asyncio
    async def test_publish(self, post_repo, author):
        """Should publish post"""
        post = await post_repo.save(Post(author_id=author.id, title="Draft", content="..."))
        assert post.published is False
        
        published = await post_repo.publish(post.id)
        
        assert published is not None
        assert published.published is True
    
    @pytest.mark.asyncio
    async def test_delete(self, post_repo, author):
        """Should delete post"""
        post = await post_repo.save(Post(author_id=author.id, title="Delete Me", content="..."))
        
        result = await post_repo.delete(post.id)
        
        assert result is True
        assert await post_repo.find_by_id(post.id) is None


# ============================================================
# Blog Service Tests
# ============================================================

class TestAsyncBlogService:
    """Test async blog service"""
    
    @pytest.mark.asyncio
    async def test_register_user(self, blog_service, user_repo):
        """Should register new user"""
        user = await blog_service.register_user("new@example.com", "New User")
        
        assert user.id is not None
        assert await user_repo.count() == 1
    
    @pytest.mark.asyncio
    async def test_register_duplicate_email(self, blog_service):
        """Should reject duplicate email"""
        await blog_service.register_user("taken@example.com", "First")
        
        with pytest.raises(ValueError) as exc:
            await blog_service.register_user("taken@example.com", "Second")
        
        assert "already registered" in str(exc.value)
    
    @pytest.mark.asyncio
    async def test_create_draft(self, blog_service, post_repo):
        """Should create draft post"""
        user = await blog_service.register_user("author@example.com", "Author")
        
        post = await blog_service.create_draft(user.id, "My Post", "Content here")
        
        assert post.id is not None
        assert post.published is False
    
    @pytest.mark.asyncio
    async def test_create_draft_user_not_found(self, blog_service):
        """Should reject unknown user"""
        with pytest.raises(ValueError) as exc:
            await blog_service.create_draft(9999, "Title", "Content")
        
        assert "not found" in str(exc.value)
    
    @pytest.mark.asyncio
    async def test_create_draft_inactive_user(self, blog_service, user_repo):
        """Should reject inactive user"""
        user = await user_repo.save(User(email="inactive@example.com", name="Inactive", is_active=False))
        
        with pytest.raises(ValueError) as exc:
            await blog_service.create_draft(user.id, "Title", "Content")
        
        assert "inactive" in str(exc.value)
    
    @pytest.mark.asyncio
    async def test_publish_post(self, blog_service):
        """Should publish post"""
        user = await blog_service.register_user("pub@example.com", "Publisher")
        post = await blog_service.create_draft(user.id, "To Publish", "...")
        
        published = await blog_service.publish_post(post.id)
        
        assert published.published is True
    
    @pytest.mark.asyncio
    async def test_get_user_feed(self, blog_service):
        """Should return user feed summary"""
        user = await blog_service.register_user("feed@example.com", "Feeder")
        
        # Create posts
        post1 = await blog_service.create_draft(user.id, "Draft 1", "...")
        post2 = await blog_service.create_draft(user.id, "Draft 2", "...")
        post3 = await blog_service.create_draft(user.id, "Published", "...")
        await blog_service.publish_post(post3.id)
        
        feed = await blog_service.get_user_feed(user.id)
        
        assert feed["user"] == "Feeder"
        assert feed["total_posts"] == 3
        assert feed["published"] == 1
        assert feed["drafts"] == 2


# ============================================================
# Integration Tests
# ============================================================

class TestAsyncIntegration:
    """Integration tests for complete workflows"""
    
    @pytest.mark.asyncio
    async def test_complete_blogging_workflow(self, blog_service, post_repo):
        """Test complete blogging workflow"""
        
        # Register user
        user = await blog_service.register_user("blogger@example.com", "Blogger")
        assert user.id is not None
        
        # Create drafts
        draft1 = await blog_service.create_draft(user.id, "First Draft", "Content 1")
        draft2 = await blog_service.create_draft(user.id, "Second Draft", "Content 2")
        draft3 = await blog_service.create_draft(user.id, "Third Draft", "Content 3")
        
        # Publish some
        await blog_service.publish_post(draft1.id)
        await blog_service.publish_post(draft3.id)
        
        # Verify
        published = await post_repo.find_published()
        assert len(published) == 2
        
        drafts = await post_repo.find_drafts(user.id)
        assert len(drafts) == 1
        
        feed = await blog_service.get_user_feed(user.id)
        assert feed["total_posts"] == 3
        assert feed["published"] == 2
        assert feed["drafts"] == 1
