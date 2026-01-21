"""
Testing Services with Fake Repositories

Demonstrates:
- Testing without database
- Using fake repositories
- Clean test patterns
"""

import pytest
from fakes import FakeUserRepository, FakePostRepository, User, Post
from service import UserService, BlogService


# ============================================================
# Fixtures
# ============================================================

@pytest.fixture
def user_repo():
    """Fresh fake user repository for each test"""
    return FakeUserRepository()


@pytest.fixture
def post_repo():
    """Fresh fake post repository for each test"""
    return FakePostRepository()


@pytest.fixture
def user_service(user_repo):
    """UserService with fake repository"""
    return UserService(user_repo)


@pytest.fixture
def blog_service(user_repo, post_repo):
    """BlogService with fake repositories"""
    return BlogService(user_repo, post_repo)


@pytest.fixture
def active_user(user_repo):
    """Pre-created active user for tests"""
    return user_repo.add_user(User(email="alice@example.com", name="Alice"))


# ============================================================
# UserService Tests
# ============================================================

class TestUserServiceRegister:
    """Test user registration"""
    
    def test_register_new_user(self, user_service, user_repo):
        """Should create user with auto-generated ID"""
        user = user_service.register("new@example.com", "New User")
        
        assert user.id is not None
        assert user.email == "new@example.com"
        assert user.name == "New User"
        assert user.is_active is True
        assert user_repo.count() == 1
    
    def test_register_invalid_email_raises(self, user_service):
        """Should reject invalid email"""
        with pytest.raises(ValueError) as exc:
            user_service.register("invalid-email", "Test")
        
        assert "Invalid email" in str(exc.value)
    
    def test_register_duplicate_email_raises(self, user_service, user_repo):
        """Should reject duplicate email"""
        user_repo.add_user(User(email="taken@example.com", name="Existing"))
        
        with pytest.raises(ValueError) as exc:
            user_service.register("taken@example.com", "Duplicate")
        
        assert "already registered" in str(exc.value)


class TestUserServiceOperations:
    """Test user operations"""
    
    def test_get_user_by_id(self, user_service, active_user):
        """Should find user by ID"""
        found = user_service.get_user(active_user.id)
        
        assert found is not None
        assert found.id == active_user.id
        assert found.email == active_user.email
    
    def test_get_nonexistent_user(self, user_service):
        """Should return None for missing user"""
        found = user_service.get_user(9999)
        
        assert found is None
    
    def test_deactivate_user(self, user_service, active_user):
        """Should deactivate user"""
        assert active_user.is_active is True
        
        result = user_service.deactivate(active_user.id)
        
        assert result is True
        assert active_user.is_active is False
    
    def test_deactivate_nonexistent_user(self, user_service):
        """Should return False for missing user"""
        result = user_service.deactivate(9999)
        
        assert result is False
    
    def test_delete_user(self, user_service, user_repo, active_user):
        """Should delete user"""
        assert user_repo.count() == 1
        
        result = user_service.delete_user(active_user.id)
        
        assert result is True
        assert user_repo.count() == 0


# ============================================================
# BlogService Tests
# ============================================================

class TestBlogServiceCreateDraft:
    """Test draft creation"""
    
    def test_create_draft(self, blog_service, post_repo, active_user):
        """Should create draft post"""
        post = blog_service.create_draft(
            user_id=active_user.id,
            title="My Post",
            content="Hello World"
        )
        
        assert post.id is not None
        assert post.title == "My Post"
        assert post.published is False
        assert post_repo.count() == 1
    
    def test_create_draft_user_not_found(self, blog_service):
        """Should reject nonexistent user"""
        with pytest.raises(ValueError) as exc:
            blog_service.create_draft(9999, "Title", "Content")
        
        assert "User not found" in str(exc.value)
    
    def test_create_draft_inactive_user(self, blog_service, user_repo):
        """Should reject inactive user"""
        inactive = user_repo.add_user(
            User(email="inactive@example.com", name="Inactive", is_active=False)
        )
        
        with pytest.raises(ValueError) as exc:
            blog_service.create_draft(inactive.id, "Title", "Content")
        
        assert "inactive" in str(exc.value)


class TestBlogServicePublish:
    """Test publishing posts"""
    
    @pytest.fixture
    def draft_post(self, blog_service, active_user):
        """Pre-created draft post"""
        return blog_service.create_draft(active_user.id, "Draft", "Content")
    
    def test_publish_post(self, blog_service, draft_post):
        """Should publish draft"""
        assert draft_post.published is False
        
        published = blog_service.publish(draft_post.id)
        
        assert published.published is True
    
    def test_publish_nonexistent_post(self, blog_service):
        """Should reject missing post"""
        with pytest.raises(ValueError) as exc:
            blog_service.publish(9999)
        
        assert "not found" in str(exc.value)
    
    def test_publish_already_published(self, blog_service, draft_post):
        """Should reject already published post"""
        blog_service.publish(draft_post.id)
        
        with pytest.raises(ValueError) as exc:
            blog_service.publish(draft_post.id)
        
        assert "already published" in str(exc.value)


class TestBlogServiceQueries:
    """Test querying posts"""
    
    def test_get_published_posts(self, blog_service, post_repo, active_user):
        """Should return only published posts"""
        draft = blog_service.create_draft(active_user.id, "Draft", "...")
        published = blog_service.create_draft(active_user.id, "Published", "...")
        blog_service.publish(published.id)
        
        posts = blog_service.get_published_posts()
        
        assert len(posts) == 1
        assert posts[0].title == "Published"
    
    def test_get_user_posts(self, blog_service, user_repo, active_user):
        """Should return all posts by user"""
        other = user_repo.add_user(User(email="other@example.com", name="Other"))
        
        blog_service.create_draft(active_user.id, "Alice Post 1", "...")
        blog_service.create_draft(active_user.id, "Alice Post 2", "...")
        blog_service.create_draft(other.id, "Other Post", "...")
        
        alice_posts = blog_service.get_user_posts(active_user.id)
        
        assert len(alice_posts) == 2


class TestBlogServiceDelete:
    """Test deleting posts"""
    
    def test_delete_own_post(self, blog_service, post_repo, active_user):
        """Should delete own post"""
        post = blog_service.create_draft(active_user.id, "Delete Me", "...")
        
        result = blog_service.delete_post(post.id, active_user.id)
        
        assert result is True
        assert post_repo.count() == 0
    
    def test_delete_other_users_post(self, blog_service, user_repo, active_user):
        """Should reject deleting another user's post"""
        other = user_repo.add_user(User(email="other@example.com", name="Other"))
        post = blog_service.create_draft(active_user.id, "Alice's Post", "...")
        
        with pytest.raises(ValueError) as exc:
            blog_service.delete_post(post.id, other.id)
        
        assert "another user's post" in str(exc.value)
    
    def test_delete_nonexistent_post(self, blog_service, active_user):
        """Should return False for missing post"""
        result = blog_service.delete_post(9999, active_user.id)
        
        assert result is False


# ============================================================
# Integration Style Tests
# ============================================================

class TestBlogWorkflow:
    """End-to-end workflow tests"""
    
    def test_complete_blogging_workflow(self, blog_service, user_repo, post_repo):
        """Test complete user journey: register -> write -> publish"""
        
        # User registers (using repository directly for simplicity)
        user = user_repo.add_user(User(email="blogger@example.com", name="Blogger"))
        
        # Create multiple drafts
        draft1 = blog_service.create_draft(user.id, "First Post", "Content 1")
        draft2 = blog_service.create_draft(user.id, "Second Post", "Content 2")
        draft3 = blog_service.create_draft(user.id, "Third Post", "Content 3")
        
        assert post_repo.count() == 3
        assert post_repo.count_published() == 0
        
        # Publish some
        blog_service.publish(draft1.id)
        blog_service.publish(draft3.id)
        
        assert post_repo.count_published() == 2
        
        # Delete a draft
        blog_service.delete_post(draft2.id, user.id)
        
        assert post_repo.count() == 2
        
        # Verify final state
        user_posts = blog_service.get_user_posts(user.id)
        published_posts = blog_service.get_published_posts()
        
        assert len(user_posts) == 2
        assert len(published_posts) == 2
