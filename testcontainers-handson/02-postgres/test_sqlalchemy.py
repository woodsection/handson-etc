"""SQLAlchemy Model Tests with Real PostgreSQL"""

import pytest
from sqlalchemy import select
from models import User, Post


class TestUserModel:
    """Test User model with real PostgreSQL"""
    
    def test_create_user(self, session):
        """Create a user and verify it persists"""
        user = User(email="alice@example.com", name="Alice")
        session.add(user)
        session.flush()
        
        assert user.id is not None
        assert user.created_at is not None
    
    def test_user_email_unique(self, session, user_factory):
        """Email must be unique"""
        user_factory(email="unique@example.com")
        
        # Try to create another user with same email
        duplicate = User(email="unique@example.com", name="Duplicate")
        session.add(duplicate)
        
        with pytest.raises(Exception):  # IntegrityError
            session.flush()
    
    def test_user_has_posts_relationship(self, session, user_factory, post_factory):
        """User.posts relationship works"""
        user = user_factory()
        post1 = post_factory(author_id=user.id, title="First Post")
        post2 = post_factory(author_id=user.id, title="Second Post")
        
        session.refresh(user)
        
        assert len(user.posts) == 2
        assert post1 in user.posts
        assert post2 in user.posts
    
    def test_cascade_delete(self, session, user_factory, post_factory):
        """Deleting user cascades to posts"""
        user = user_factory()
        post = post_factory(author_id=user.id)
        post_id = post.id
        
        session.delete(user)
        session.flush()
        
        # Post should be deleted too
        result = session.get(Post, post_id)
        assert result is None


class TestPostModel:
    """Test Post model with real PostgreSQL"""
    
    def test_create_post(self, session, user_factory):
        """Create a post"""
        user = user_factory()
        
        post = Post(
            title="My Post",
            content="Hello world",
            author_id=user.id
        )
        session.add(post)
        session.flush()
        
        assert post.id is not None
        assert post.published is False
        assert post.created_at is not None
    
    def test_post_author_relationship(self, session, user_factory, post_factory):
        """Post.author relationship works"""
        user = user_factory(name="Bob")
        post = post_factory(author_id=user.id)
        
        session.refresh(post)
        
        assert post.author is not None
        assert post.author.name == "Bob"
    
    def test_foreign_key_constraint(self, session):
        """Foreign key constraint prevents orphan posts"""
        post = Post(
            title="Orphan",
            content="No author",
            author_id=99999  # Non-existent user
        )
        session.add(post)
        
        with pytest.raises(Exception):  # IntegrityError
            session.flush()


class TestQueryPatterns:
    """Test common query patterns"""
    
    def test_filter_by_email(self, session, user_factory):
        """Filter users by email"""
        user = user_factory(email="findme@example.com")
        user_factory(email="other@example.com")
        
        stmt = select(User).where(User.email == "findme@example.com")
        result = session.execute(stmt).scalar_one()
        
        assert result.id == user.id
    
    def test_filter_published_posts(self, session, user_factory, post_factory):
        """Filter only published posts"""
        user = user_factory()
        draft = post_factory(author_id=user.id, published=False)
        published = post_factory(author_id=user.id, published=True)
        
        stmt = select(Post).where(Post.published == True)
        results = list(session.execute(stmt).scalars().all())
        
        assert len(results) == 1
        assert results[0].id == published.id
    
    def test_join_query(self, session, user_factory, post_factory):
        """Join query across tables"""
        alice = user_factory(name="Alice", email="alice@test.com")
        bob = user_factory(name="Bob", email="bob@test.com")
        
        post_factory(author_id=alice.id, title="Alice's Post")
        post_factory(author_id=bob.id, title="Bob's Post")
        
        # Find posts by users named "Alice"
        stmt = (
            select(Post)
            .join(User)
            .where(User.name == "Alice")
        )
        results = list(session.execute(stmt).scalars().all())
        
        assert len(results) == 1
        assert results[0].title == "Alice's Post"
    
    def test_ordering(self, session, user_factory, post_factory):
        """Order by created_at"""
        user = user_factory()
        post1 = post_factory(author_id=user.id, title="First")
        post2 = post_factory(author_id=user.id, title="Second")
        post3 = post_factory(author_id=user.id, title="Third")
        
        stmt = select(Post).order_by(Post.created_at.asc())
        results = list(session.execute(stmt).scalars().all())
        
        # Should be in creation order
        titles = [p.title for p in results]
        assert titles == ["First", "Second", "Third"]


class TestTransactionIsolation:
    """Verify test isolation with transactions"""
    
    def test_create_data_first(self, session, user_factory):
        """Create data in first test"""
        user_factory(email="isolation-test@example.com")
        
        stmt = select(User).where(User.email == "isolation-test@example.com")
        result = session.execute(stmt).scalar_one_or_none()
        assert result is not None
    
    def test_data_not_visible_second(self, session):
        """Data from previous test should not be visible"""
        stmt = select(User).where(User.email == "isolation-test@example.com")
        result = session.execute(stmt).scalar_one_or_none()
        
        # Previous test's data was rolled back
        assert result is None
