"""Repository Tests with Real PostgreSQL"""

import pytest
from models import User, Post
from repository import UserRepository, PostRepository


class TestUserRepository:
    """Test UserRepository with real PostgreSQL"""
    
    @pytest.fixture
    def repo(self, session):
        return UserRepository(session)
    
    def test_create_user(self, repo, session):
        """Create a user through repository"""
        user = User(email="repo@example.com", name="Repo User")
        created = repo.create(user)
        
        assert created.id is not None
        assert created.email == "repo@example.com"
    
    def test_get_by_id(self, repo, session):
        """Get user by ID"""
        user = User(email="getbyid@example.com", name="Test")
        repo.create(user)
        
        found = repo.get_by_id(user.id)
        
        assert found is not None
        assert found.email == "getbyid@example.com"
    
    def test_get_by_id_not_found(self, repo):
        """Get non-existent user returns None"""
        found = repo.get_by_id(99999)
        assert found is None
    
    def test_get_by_email(self, repo):
        """Get user by email"""
        user = User(email="byemail@example.com", name="Email User")
        repo.create(user)
        
        found = repo.get_by_email("byemail@example.com")
        
        assert found is not None
        assert found.id == user.id
    
    def test_get_by_email_not_found(self, repo):
        """Get user by non-existent email returns None"""
        found = repo.get_by_email("nonexistent@example.com")
        assert found is None
    
    def test_list_all(self, repo):
        """List all users"""
        user1 = User(email="user1@example.com", name="User 1")
        user2 = User(email="user2@example.com", name="User 2")
        repo.create(user1)
        repo.create(user2)
        
        users = repo.list_all()
        
        assert len(users) == 2
    
    def test_list_all_empty(self, repo):
        """List all when no users"""
        users = repo.list_all()
        assert users == []
    
    def test_delete_user(self, repo):
        """Delete a user"""
        user = User(email="delete@example.com", name="To Delete")
        repo.create(user)
        user_id = user.id
        
        repo.delete(user)
        
        found = repo.get_by_id(user_id)
        assert found is None


class TestPostRepository:
    """Test PostRepository with real PostgreSQL"""
    
    @pytest.fixture
    def user(self, session):
        """Create a test user"""
        user = User(email="postauthor@example.com", name="Author")
        session.add(user)
        session.flush()
        return user
    
    @pytest.fixture
    def repo(self, session):
        return PostRepository(session)
    
    def test_create_post(self, repo, user):
        """Create a post"""
        post = Post(title="Test", content="Content", author_id=user.id)
        created = repo.create(post)
        
        assert created.id is not None
        assert created.published is False
    
    def test_get_by_id(self, repo, user):
        """Get post by ID"""
        post = Post(title="Find Me", content="...", author_id=user.id)
        repo.create(post)
        
        found = repo.get_by_id(post.id)
        
        assert found is not None
        assert found.title == "Find Me"
    
    def test_list_by_author(self, repo, user, session):
        """List posts by author"""
        post1 = Post(title="Post 1", content="...", author_id=user.id)
        post2 = Post(title="Post 2", content="...", author_id=user.id)
        repo.create(post1)
        repo.create(post2)
        
        # Create another user with posts
        other = User(email="other@example.com", name="Other")
        session.add(other)
        session.flush()
        other_post = Post(title="Other Post", content="...", author_id=other.id)
        repo.create(other_post)
        
        # Should only get first user's posts
        posts = repo.list_by_author(user.id)
        
        assert len(posts) == 2
        assert all(p.author_id == user.id for p in posts)
    
    def test_list_published(self, repo, user):
        """List only published posts"""
        draft = Post(title="Draft", content="...", author_id=user.id, published=False)
        published1 = Post(title="Published 1", content="...", author_id=user.id, published=True)
        published2 = Post(title="Published 2", content="...", author_id=user.id, published=True)
        
        repo.create(draft)
        repo.create(published1)
        repo.create(published2)
        
        posts = repo.list_published()
        
        assert len(posts) == 2
        assert all(p.published for p in posts)
    
    def test_publish_post(self, repo, user):
        """Publish a draft post"""
        post = Post(title="Draft", content="...", author_id=user.id, published=False)
        repo.create(post)
        
        assert post.published is False
        
        repo.publish(post)
        
        assert post.published is True
    
    def test_delete_post(self, repo, user):
        """Delete a post"""
        post = Post(title="Delete Me", content="...", author_id=user.id)
        repo.create(post)
        post_id = post.id
        
        repo.delete(post)
        
        found = repo.get_by_id(post_id)
        assert found is None


class TestRepositoryInteraction:
    """Test repositories working together"""
    
    def test_user_with_posts_workflow(self, session):
        """Full workflow: create user, add posts, query"""
        user_repo = UserRepository(session)
        post_repo = PostRepository(session)
        
        # Create user
        user = user_repo.create(User(email="workflow@example.com", name="Writer"))
        
        # Create posts
        post1 = post_repo.create(Post(
            title="First Article",
            content="Introduction...",
            author_id=user.id
        ))
        post2 = post_repo.create(Post(
            title="Second Article",
            content="More content...",
            author_id=user.id
        ))
        
        # Publish one
        post_repo.publish(post1)
        
        # Query
        all_posts = post_repo.list_by_author(user.id)
        published = post_repo.list_published()
        
        assert len(all_posts) == 2
        assert len(published) == 1
        assert published[0].title == "First Article"
