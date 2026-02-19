"""Unit Tests for User Module (new architecture).

Tests the application-layer UserService using mocked repository.
"""

import pytest
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from src.application.dto.user_dto import (
    CreateChildRequest,
    CreateUserRequest,
    UpdateInvestmentProfileRequest,
    UpdateProfileRequest,
    UpdateSettingsRequest,
)
from src.core.exceptions import (
    DuplicateEntityException,
    EntityNotFoundException,
    InvalidEntityStateException,
    ValidationException,
)
from src.infrastructure.database.models.enums import AccountStatus, UserRole

# Import conftest helper via tests package path
from tests.conftest import make_user_model

pytestmark = pytest.mark.asyncio(loop_scope="function")


# =============================================================================
# CREATE USER
# =============================================================================


class TestCreateUser:
    """Tests for UserService.create_user."""

    async def test_create_user_success(self, user_service, mock_user_repo):
        request = CreateUserRequest(
            email="new@example.com",
            full_name="New User",
        )
        result = await user_service.create_user(request)

        assert result.email == "new@example.com"
        assert result.full_name == "New User"
        mock_user_repo.create.assert_awaited_once()

    async def test_create_user_duplicate_email(self, user_service, mock_user_repo):
        existing = make_user_model(email="dup@example.com")
        mock_user_repo.get_by_email.return_value = existing

        request = CreateUserRequest(email="dup@example.com", full_name="Dup")
        with pytest.raises(DuplicateEntityException):
            await user_service.create_user(request)

    async def test_create_child_without_parent_id(self, user_service, mock_user_repo):
        request = CreateUserRequest(
            email="child@example.com",
            full_name="Child",
            role=UserRole.CHILD,
        )
        with pytest.raises(ValidationException, match="parent_id"):
            await user_service.create_user(request)


# =============================================================================
# GET USER
# =============================================================================


class TestGetUser:
    """Tests for UserService.get_user."""

    async def test_get_user_success(self, user_service, mock_user_repo):
        user = make_user_model(email="found@example.com")
        mock_user_repo.get_by_id.return_value = user

        result = await user_service.get_user(user.id)
        assert result.email == "found@example.com"

    async def test_get_user_not_found(self, user_service, mock_user_repo):
        mock_user_repo.get_by_id.return_value = None

        with pytest.raises(EntityNotFoundException):
            await user_service.get_user(uuid4())

    async def test_get_user_by_email(self, user_service, mock_user_repo):
        user = make_user_model(email="email@example.com")
        mock_user_repo.get_by_email.return_value = user

        result = await user_service.get_user_by_email("email@example.com")
        assert result.email == "email@example.com"


# =============================================================================
# UPDATE PROFILE
# =============================================================================


class TestUpdateProfile:
    """Tests for UserService.update_profile."""

    async def test_update_profile_success(self, user_service, mock_user_repo):
        user = make_user_model()
        mock_user_repo.get_by_id.return_value = user

        request = UpdateProfileRequest(full_name="Updated Name", bio="Hello")
        result = await user_service.update_profile(user.id, request)

        assert result.full_name == "Updated Name"
        assert result.bio == "Hello"
        mock_user_repo.update.assert_awaited_once()

    async def test_update_profile_user_not_found(self, user_service, mock_user_repo):
        mock_user_repo.get_by_id.return_value = None

        request = UpdateProfileRequest(full_name="XX")
        with pytest.raises(EntityNotFoundException):
            await user_service.update_profile(uuid4(), request)


# =============================================================================
# UPDATE SETTINGS
# =============================================================================


class TestUpdateSettings:
    """Tests for UserService.update_settings."""

    async def test_update_settings_merge(self, user_service, mock_user_repo):
        user = make_user_model(settings={"theme": "dark", "language": "vi"})
        mock_user_repo.get_by_id.return_value = user

        request = UpdateSettingsRequest(theme="light")
        result = await user_service.update_settings(user.id, request)

        # Settings should merge
        assert user.settings["theme"] == "light"
        assert user.settings["language"] == "vi"


# =============================================================================
# UPDATE INVESTMENT PROFILE
# =============================================================================


class TestUpdateInvestmentProfile:
    async def test_update_investment_profile(self, user_service, mock_user_repo):
        user = make_user_model(investment_profile={"risk_tolerance": "moderate"})
        mock_user_repo.get_by_id.return_value = user

        request = UpdateInvestmentProfileRequest(risk_tolerance="aggressive")
        await user_service.update_investment_profile(user.id, request)

        assert user.investment_profile["risk_tolerance"] == "aggressive"


# =============================================================================
# STATUS MANAGEMENT
# =============================================================================


class TestStatusManagement:
    async def test_activate_user(self, user_service, mock_user_repo):
        user = make_user_model(status=AccountStatus.PENDING_VERIFICATION)
        mock_user_repo.get_by_id.return_value = user

        result = await user_service.activate_user(user.id)
        assert result.status == AccountStatus.ACTIVE

    async def test_suspend_user(self, user_service, mock_user_repo):
        user = make_user_model()
        mock_user_repo.get_by_id.return_value = user

        result = await user_service.suspend_user(user.id)
        assert result.status == AccountStatus.SUSPENDED

    async def test_promote_child_fails(self, user_service, mock_user_repo):
        child = make_user_model(role=UserRole.CHILD)
        mock_user_repo.get_by_id.return_value = child

        with pytest.raises(InvalidEntityStateException, match="child"):
            await user_service.promote_to_parent(child.id)


# =============================================================================
# CHILDREN
# =============================================================================


class TestChildren:
    async def test_get_children_success(self, user_service, mock_user_repo):
        parent = make_user_model(role=UserRole.PARENT)
        child = make_user_model(
            email="child@example.com",
            full_name="Kid",
            role=UserRole.CHILD,
            parent_id=parent.id,
        )
        mock_user_repo.get_by_id.return_value = parent
        mock_user_repo.get_children.return_value = [child]

        result = await user_service.get_children(parent.id)
        assert len(result) == 1
        assert result[0].full_name == "Kid"

    async def test_get_children_not_parent(self, user_service, mock_user_repo):
        child = make_user_model(role=UserRole.CHILD)
        mock_user_repo.get_by_id.return_value = child

        with pytest.raises(InvalidEntityStateException, match="parent"):
            await user_service.get_children(child.id)

    async def test_create_child_success(self, user_service, mock_user_repo):
        parent = make_user_model(role=UserRole.ADULT)
        mock_user_repo.get_by_id.return_value = parent
        mock_user_repo.get_by_email.return_value = None

        dob = datetime.now(timezone.utc) - timedelta(days=365 * 10)
        request = CreateChildRequest(full_name="Child", date_of_birth=dob)
        result = await user_service.create_child_account(parent.id, request)

        assert result.full_name == "Child"
        assert result.role == UserRole.CHILD
        mock_user_repo.create.assert_awaited_once()

    async def test_create_child_invalid_age(self, user_service, mock_user_repo):
        parent = make_user_model(role=UserRole.ADULT)
        mock_user_repo.get_by_id.return_value = parent

        dob = datetime.now(timezone.utc) - timedelta(days=365 * 3)  # 3 years old
        request = CreateChildRequest(full_name="Baby", date_of_birth=dob)

        with pytest.raises(ValidationException, match="7-17"):
            await user_service.create_child_account(parent.id, request)

    async def test_create_child_promotes_parent(self, user_service, mock_user_repo):
        parent = make_user_model(role=UserRole.ADULT)
        mock_user_repo.get_by_id.return_value = parent
        mock_user_repo.get_by_email.return_value = None

        dob = datetime.now(timezone.utc) - timedelta(days=365 * 14)
        request = CreateChildRequest(full_name="Teen", date_of_birth=dob)
        await user_service.create_child_account(parent.id, request)

        # Parent should be promoted
        assert parent.role == UserRole.PARENT


# =============================================================================
# DELETE
# =============================================================================


class TestDeleteUser:
    async def test_delete_user_success(self, user_service, mock_user_repo):
        user = make_user_model()
        mock_user_repo.get_by_id.return_value = user
        mock_user_repo.get_children.return_value = []

        result = await user_service.delete_user(user.id)
        assert result is True

    async def test_delete_user_with_children(self, user_service, mock_user_repo):
        user = make_user_model()
        child = make_user_model(role=UserRole.CHILD, parent_id=user.id)
        mock_user_repo.get_by_id.return_value = user
        mock_user_repo.get_children.return_value = [child]

        with pytest.raises(InvalidEntityStateException, match="children"):
            await user_service.delete_user(user.id)
