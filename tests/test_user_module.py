"""
Unit Tests for User Module
Based on 02-USER-MODULE.md requirements

Test Cases:
- TC-USR-001: Get Profile - Success
- TC-USR-002: Get Profile - User Not Found
- TC-USR-003: Update Profile - Success
- TC-USR-004: Update Profile - Invalid Name
- TC-USR-005: Update Settings - Success
- TC-USR-006: Get Children - Success
- TC-USR-007: Get Children - Not a Parent
- TC-USR-008: Create Child - Success
- TC-USR-009: Create Child - Invalid Age
- TC-USR-010: Create User - Email Already Exists
"""

import pytest
import asyncio
from datetime import datetime, timedelta
from typing import Generator

# Domain
from src.domain.user import (
    User, Email, PhoneNumber, UserRole, AccountStatus,
    UserSettings, InvestmentProfile, RiskTolerance
)

# Infrastructure
from src.infrastructure.repositories import InMemoryUserRepository

# Services
from src.services.user_service import UserService


# =============================================================================
# Configure pytest-asyncio mode
# =============================================================================
pytestmark = pytest.mark.asyncio(loop_scope="function")


# =============================================================================
# Fixtures
# =============================================================================

@pytest.fixture
def user_repository() -> InMemoryUserRepository:
    """Create fresh in-memory user repository"""
    return InMemoryUserRepository()


@pytest.fixture
def user_service(user_repository: InMemoryUserRepository) -> UserService:
    """Create user service with repository"""
    return UserService(user_repository)


@pytest.fixture
def sample_user_data() -> dict:
    """Sample user data for creating test users"""
    return {
        "email": "test@example.com",
        "full_name": "Test User",
        "role": UserRole.ADULT,
        "phone": "0901234567",
    }


@pytest.fixture
def parent_user_data() -> dict:
    """Parent user data for creating test parents"""
    return {
        "email": "parent@example.com",
        "full_name": "Parent User",
        "role": UserRole.PARENT,
        "phone": "0907654321",
        "date_of_birth": datetime(1985, 1, 1),
    }


# =============================================================================
# Helper functions
# =============================================================================
async def create_and_save_user(repo: InMemoryUserRepository, data: dict) -> User:
    """Helper to create and save a user"""
    user = User(
        email=Email(data["email"]),
        full_name=data["full_name"],
        role=data.get("role", UserRole.ADULT),
        phone=PhoneNumber(data["phone"]) if data.get("phone") else None,
        date_of_birth=data.get("date_of_birth"),
    )
    user.activate()
    await repo.save(user)
    return user


# =============================================================================
# TC-USR-001: Get Profile - Success
# =============================================================================
async def test_get_profile_success(
    user_service: UserService,
    user_repository: InMemoryUserRepository,
    sample_user_data: dict,
):
    """TC-USR-001: Should return user profile successfully"""
    # Create user first
    user = await create_and_save_user(user_repository, sample_user_data)
    
    result = await user_service.get_user(user.id)
    
    assert result.is_success
    assert result.value.id == user.id
    assert str(result.value.email) == "test@example.com"
    assert result.value.full_name == "Test User"
    assert result.value.role == UserRole.ADULT


# =============================================================================
# TC-USR-002: Get Profile - User Not Found
# =============================================================================
async def test_get_profile_not_found(user_service: UserService):
    """TC-USR-002: Should return error when user not found"""
    result = await user_service.get_user("non-existent-id")
    
    assert result.is_failure
    assert result.error == "User not found"


# =============================================================================
# TC-USR-003: Update Profile - Success
# =============================================================================
async def test_update_profile_success(
    user_service: UserService,
    user_repository: InMemoryUserRepository,
    sample_user_data: dict,
):
    """TC-USR-003: Should update user profile successfully"""
    user = await create_and_save_user(user_repository, sample_user_data)
    
    result = await user_service.update_profile(
        user_id=user.id,
        full_name="Updated Name",
        phone="0909999999",
        bio="This is my bio",
        avatar_url="https://example.com/avatar.jpg",
    )
    
    assert result.is_success
    assert result.value.full_name == "Updated Name"
    assert result.value.bio == "This is my bio"
    assert result.value.avatar_url == "https://example.com/avatar.jpg"


# =============================================================================
# TC-USR-004: Update Profile - Invalid Name
# =============================================================================
async def test_update_profile_invalid_name(
    user_service: UserService,
    user_repository: InMemoryUserRepository,
    sample_user_data: dict,
):
    """TC-USR-004: Should reject update with invalid name length"""
    user = await create_and_save_user(user_repository, sample_user_data)
    
    # Name too short
    result = await user_service.update_profile(
        user_id=user.id,
        full_name="A",  # Less than 2 characters
    )
    
    assert result.is_failure
    assert "2-100 characters" in result.error


# =============================================================================
# TC-USR-005: Update Settings - Success
# =============================================================================
async def test_update_settings_success(
    user_service: UserService,
    user_repository: InMemoryUserRepository,
    sample_user_data: dict,
):
    """TC-USR-005: Should update user settings successfully"""
    user = await create_and_save_user(user_repository, sample_user_data)
    
    result = await user_service.update_settings(
        user_id=user.id,
        settings_data={
            "theme": "dark",
            "language": "en",
            "push_enabled": False,
        },
    )
    
    assert result.is_success
    assert result.value.settings.theme == "dark"
    assert result.value.settings.language == "en"
    assert result.value.settings.push_enabled == False
    # Other settings should remain default
    assert result.value.settings.confirm_before_order == True


# =============================================================================
# TC-USR-006: Get Children - Success
# =============================================================================
async def test_get_children_success(
    user_service: UserService,
    user_repository: InMemoryUserRepository,
    parent_user_data: dict,
):
    """TC-USR-006: Should return children list for parent"""
    # Create parent
    parent = await create_and_save_user(user_repository, parent_user_data)
    
    # Create a child for the parent
    child = User(
        email=Email("child@example.com"),
        full_name="Child User",
        role=UserRole.CHILD,
        date_of_birth=datetime.now() - timedelta(days=365 * 10),  # 10 years old
        parent_id=parent.id,
    )
    await user_repository.save(child)
    
    result = await user_service.get_children(parent.id)
    
    assert result.is_success
    assert len(result.value) == 1
    assert result.value[0].full_name == "Child User"
    assert result.value[0].parent_id == parent.id


# =============================================================================
# TC-USR-007: Get Children - Not a Parent
# =============================================================================
async def test_get_children_not_a_parent(
    user_service: UserService,
    user_repository: InMemoryUserRepository,
):
    """TC-USR-007: Should return error when user is a child"""
    child = User(
        email=Email("childonly@example.com"),
        full_name="Child Only",
        role=UserRole.CHILD,
        date_of_birth=datetime.now() - timedelta(days=365 * 10),
    )
    await user_repository.save(child)
    
    result = await user_service.get_children(child.id)
    
    assert result.is_failure
    assert "not a parent" in result.error.lower()


# =============================================================================
# TC-USR-008: Create Child - Success
# =============================================================================
async def test_create_child_success(
    user_service: UserService,
    user_repository: InMemoryUserRepository,
    parent_user_data: dict,
):
    """TC-USR-008: Should create child account successfully"""
    parent = await create_and_save_user(user_repository, parent_user_data)
    child_dob = datetime.now() - timedelta(days=365 * 10)  # 10 years old
    
    result = await user_service.create_child_account(
        parent_id=parent.id,
        full_name="New Child",
        date_of_birth=child_dob,
    )
    
    assert result.is_success
    assert result.value.full_name == "New Child"
    assert result.value.role == UserRole.CHILD
    assert result.value.parent_id == parent.id
    assert result.value.status == AccountStatus.ACTIVE


# =============================================================================
# TC-USR-009: Create Child - Invalid Age
# =============================================================================
async def test_create_child_invalid_age(
    user_service: UserService,
    user_repository: InMemoryUserRepository,
    parent_user_data: dict,
):
    """TC-USR-009: Should reject child creation with invalid age"""
    parent = await create_and_save_user(user_repository, parent_user_data)
    
    # Too young (5 years old)
    too_young_dob = datetime.now() - timedelta(days=365 * 5)
    
    result = await user_service.create_child_account(
        parent_id=parent.id,
        full_name="Too Young",
        date_of_birth=too_young_dob,
    )
    
    assert result.is_failure
    assert "7-17 years old" in result.error
    
    # Too old (20 years old)
    too_old_dob = datetime.now() - timedelta(days=365 * 20)
    
    result = await user_service.create_child_account(
        parent_id=parent.id,
        full_name="Too Old",
        date_of_birth=too_old_dob,
    )
    
    assert result.is_failure
    assert "7-17 years old" in result.error


# =============================================================================
# TC-USR-010: Create User - Email Already Exists
# =============================================================================
async def test_create_user_email_exists(
    user_service: UserService,
    user_repository: InMemoryUserRepository,
    sample_user_data: dict,
):
    """TC-USR-010: Should reject user creation with existing email"""
    await create_and_save_user(user_repository, sample_user_data)
    
    result = await user_service.create_user(
        email="test@example.com",  # Same as sample_user
        full_name="Another User",
    )
    
    assert result.is_failure
    assert "already registered" in result.error.lower()


# =============================================================================
# TC-USR-011: Update Investment Profile
# =============================================================================
async def test_update_investment_profile(
    user_service: UserService,
    user_repository: InMemoryUserRepository,
    sample_user_data: dict,
):
    """Should update investment profile successfully"""
    user = await create_and_save_user(user_repository, sample_user_data)
    
    result = await user_service.update_investment_profile(
        user_id=user.id,
        risk_tolerance="AGGRESSIVE",
        investment_experience="intermediate",
        investment_goals=["capital_growth", "retirement"],
        preferred_sectors=["technology", "healthcare"],
    )
    
    assert result.is_success
    assert result.value.investment_profile.risk_tolerance == RiskTolerance.AGGRESSIVE
    assert result.value.investment_profile.investment_experience == "intermediate"
    assert "capital_growth" in result.value.investment_profile.investment_goals


# =============================================================================
# TC-USR-012: Teen Role Based on Age
# =============================================================================
async def test_teen_role_based_on_age(
    user_service: UserService,
    user_repository: InMemoryUserRepository,
    parent_user_data: dict,
):
    """Should assign TEEN role for children 13-17 years old"""
    parent = await create_and_save_user(user_repository, parent_user_data)
    teen_dob = datetime.now() - timedelta(days=365 * 15)  # 15 years old
    
    result = await user_service.create_child_account(
        parent_id=parent.id,
        full_name="Teen User",
        date_of_birth=teen_dob,
    )
    
    assert result.is_success
    assert result.value.role == UserRole.TEEN


# =============================================================================
# TC-USR-013: Activate User
# =============================================================================
async def test_activate_user(
    user_service: UserService,
    user_repository: InMemoryUserRepository,
):
    """Should activate user account"""
    # Create inactive user
    user = User(
        email=Email("inactive@example.com"),
        full_name="Inactive User",
    )
    # Default status is PENDING_VERIFICATION
    await user_repository.save(user)
    
    result = await user_service.activate_user(user.id)
    
    assert result.is_success
    assert result.value.status == AccountStatus.ACTIVE


# =============================================================================
# TC-USR-014: Promote to Parent
# =============================================================================
async def test_promote_to_parent(
    user_service: UserService,
    user_repository: InMemoryUserRepository,
    sample_user_data: dict,
):
    """Should promote adult to parent role"""
    user = await create_and_save_user(user_repository, sample_user_data)
    
    result = await user_service.promote_to_parent(user.id)
    
    assert result.is_success
    assert result.value.role == UserRole.PARENT


# =============================================================================
# TC-USR-015: Domain Model - User to_dict and from_dict
# =============================================================================
def test_user_serialization():
    """Test User entity serialization"""
    user = User(
        email=Email("serialize@example.com"),
        full_name="Serialize Test",
        role=UserRole.ADULT,
        phone=PhoneNumber("0901111111"),
        date_of_birth=datetime(1990, 5, 15),
    )
    user.activate()
    
    # Convert to dict
    user_dict = user.to_dict()
    
    assert user_dict["email"] == "serialize@example.com"
    assert user_dict["full_name"] == "Serialize Test"
    assert user_dict["role"] == "ADULT"
    assert user_dict["status"] == "ACTIVE"
    assert "settings" in user_dict
    assert "investment_profile" in user_dict
    
    # Convert back from dict
    restored_user = User.from_dict(user_dict)
    
    assert str(restored_user.email) == "serialize@example.com"
    assert restored_user.full_name == "Serialize Test"
    assert restored_user.role == UserRole.ADULT
    assert restored_user.status == AccountStatus.ACTIVE


# =============================================================================
# TC-USR-016: Domain Model - UserSettings
# =============================================================================
def test_user_settings():
    """Test UserSettings value object"""
    settings = UserSettings(
        theme="dark",
        language="en",
        push_enabled=False,
    )
    
    settings_dict = settings.to_dict()
    
    assert settings_dict["theme"] == "dark"
    assert settings_dict["language"] == "en"
    assert settings_dict["push_enabled"] == False
    
    # Restore from dict
    restored = UserSettings.from_dict(settings_dict)
    
    assert restored.theme == "dark"
    assert restored.language == "en"
    assert restored.push_enabled == False


# =============================================================================
# TC-USR-017: Email Value Object Validation
# =============================================================================
def test_email_validation():
    """Test Email value object validation"""
    # Valid email
    email = Email("valid@example.com")
    assert str(email) == "valid@example.com"
    
    # Invalid email should raise
    with pytest.raises(ValueError):
        Email("invalid-email")
    
    # Empty email should raise
    with pytest.raises(ValueError):
        Email("")


# =============================================================================
# Run tests with: pytest tests/test_user_module.py -v
# =============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
