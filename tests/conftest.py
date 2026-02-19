"""Pytest configuration for SmartVest backend tests."""

import sys
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock

from src.infrastructure.database.models.user import UserModel
from src.infrastructure.database.models.enums import AccountStatus, UserRole
from src.application.services.user_service import UserService


# ---------------------------------------------------------------------------
# Event loop
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    policy = asyncio.get_event_loop_policy()
    loop = policy.new_event_loop()
    yield loop
    loop.close()


pytest_plugins = ["pytest_asyncio"]


# ---------------------------------------------------------------------------
# Mock repository
# ---------------------------------------------------------------------------

def _simulate_db_defaults(model):
    """Simulate defaults that a DB flush would apply to a UserModel."""
    if getattr(model, "id", None) is None:
        model.id = uuid4()
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    if getattr(model, "created_at", None) is None:
        model.created_at = now
    if getattr(model, "updated_at", None) is None:
        model.updated_at = now
    if getattr(model, "email_verified", None) is None:
        model.email_verified = False
    if getattr(model, "phone_verified", None) is None:
        model.phone_verified = False
    if getattr(model, "settings", None) is None:
        model.settings = {}
    if getattr(model, "investment_profile", None) is None:
        model.investment_profile = {}
    return model


@pytest.fixture
def mock_user_repo():
    """Create a mock UserRepository with all protocol methods."""
    repo = AsyncMock()
    repo.get_by_id = AsyncMock(return_value=None)
    repo.get_by_email = AsyncMock(return_value=None)
    repo.get_all = AsyncMock(return_value=[])
    repo.get_children = AsyncMock(return_value=[])
    repo.create = AsyncMock(side_effect=_simulate_db_defaults)
    repo.update = AsyncMock(side_effect=_simulate_db_defaults)
    repo.delete = AsyncMock(return_value=True)
    repo.exists = AsyncMock(return_value=False)
    return repo


@pytest.fixture
def user_service(mock_user_repo) -> UserService:
    """Create UserService with mocked repository."""
    return UserService(user_repository=mock_user_repo)


# ---------------------------------------------------------------------------
# Sample model factories
# ---------------------------------------------------------------------------

def make_user_model(
    *,
    email: str = "test@example.com",
    full_name: str = "Test User",
    role: str = UserRole.ADULT,
    status: str = AccountStatus.ACTIVE,
    parent_id=None,
    **kwargs,
) -> UserModel:
    """Factory for creating UserModel instances for tests.

    Uses the normal SQLAlchemy constructor so that _sa_instance_state is
    properly initialised; all defaults that would normally come from the
    database are supplied explicitly.
    """
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    return UserModel(
        id=kwargs.get("id", uuid4()),
        email=email,
        full_name=full_name,
        role=role,
        phone=kwargs.get("phone"),
        date_of_birth=kwargs.get("date_of_birth"),
        parent_id=parent_id,
        avatar_url=kwargs.get("avatar_url"),
        bio=kwargs.get("bio"),
        status=status,
        password_hash=kwargs.get("password_hash"),
        last_login_at=kwargs.get("last_login_at"),
        email_verified=kwargs.get("email_verified", False),
        phone_verified=kwargs.get("phone_verified", False),
        settings=kwargs.get("settings", {}),
        investment_profile=kwargs.get("investment_profile", {}),
        created_at=kwargs.get("created_at", now),
        updated_at=kwargs.get("updated_at", now),
    )
