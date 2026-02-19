"""User Service - Application layer for user management.

Ports business logic from the old UserService, now working directly
with SQLAlchemy models and raising domain exceptions instead of Result.
"""

import secrets
from datetime import datetime, timezone
from uuid import UUID

import structlog

from src.application.dto.user_dto import (
    CreateChildRequest,
    CreateUserRequest,
    UpdateInvestmentProfileRequest,
    UpdateProfileRequest,
    UpdateSettingsRequest,
    UserDetailResponse,
    UserResponse,
    UserSettingsResponse,
    InvestmentProfileResponse,
)
from src.core.exceptions import (
    DuplicateEntityException,
    EntityNotFoundException,
    InvalidEntityStateException,
    ValidationException,
)
from src.domain.interfaces.repository import UserRepositoryProtocol
from src.infrastructure.database.models.enums import AccountStatus, UserRole
from src.infrastructure.database.models.user import UserModel

logger = structlog.get_logger(__name__)


class UserService:
    """Service for user management."""

    def __init__(self, user_repository: UserRepositoryProtocol) -> None:
        self._user_repo = user_repository

    # =========================================================================
    # CREATE
    # =========================================================================

    async def create_user(self, request: CreateUserRequest) -> UserResponse:
        """Create a new user account."""
        # Check duplicate email
        existing = await self._user_repo.get_by_email(request.email)
        if existing:
            raise DuplicateEntityException("User", "email", request.email)

        # Validate child requirements
        if request.role in [UserRole.CHILD, UserRole.TEEN]:
            if not request.parent_id:
                raise ValidationException("Child account requires parent_id")
            parent = await self._user_repo.get_by_id(request.parent_id)
            if not parent:
                raise EntityNotFoundException("User", str(request.parent_id))
            if parent.role in [UserRole.CHILD, UserRole.TEEN]:
                raise ValidationException("Parent must be an adult account")

        user = UserModel(
            email=request.email,
            full_name=request.full_name,
            role=request.role,
            phone=request.phone,
            date_of_birth=request.date_of_birth,
            parent_id=request.parent_id,
            status=AccountStatus.PENDING_VERIFICATION,
        )

        if request.password:
            user.password_hash = request.password  # Hash in auth module

        created = await self._user_repo.create(user)
        logger.info("user_created", user_id=str(created.id), email=created.email)
        return UserResponse.model_validate(created)

    # =========================================================================
    # READ
    # =========================================================================

    async def get_user(self, user_id: UUID) -> UserDetailResponse:
        """Get user by ID with full details."""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            raise EntityNotFoundException("User", str(user_id))
        return self._to_detail_response(user)

    async def get_user_by_email(self, email: str) -> UserDetailResponse:
        """Get user by email with full details."""
        user = await self._user_repo.get_by_email(email)
        if not user:
            raise EntityNotFoundException("User", email)
        return self._to_detail_response(user)

    async def list_users(self, limit: int = 20, offset: int = 0) -> list[UserResponse]:
        """List users with pagination."""
        users = await self._user_repo.get_all(limit=limit, offset=offset)
        return [UserResponse.model_validate(u) for u in users]

    # =========================================================================
    # UPDATE PROFILE
    # =========================================================================

    async def update_profile(
        self, user_id: UUID, request: UpdateProfileRequest
    ) -> UserResponse:
        """Update user profile fields."""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            raise EntityNotFoundException("User", str(user_id))

        if request.full_name is not None:
            user.full_name = request.full_name
        if request.phone is not None:
            user.phone = request.phone
        if request.avatar_url is not None:
            user.avatar_url = request.avatar_url
        if request.bio is not None:
            user.bio = request.bio
        if request.date_of_birth is not None:
            user.date_of_birth = request.date_of_birth

        user.touch()
        updated = await self._user_repo.update(user)
        logger.info("user_profile_updated", user_id=str(user_id))
        return UserResponse.model_validate(updated)

    # =========================================================================
    # UPDATE SETTINGS
    # =========================================================================

    async def update_settings(
        self, user_id: UUID, request: UpdateSettingsRequest
    ) -> UserResponse:
        """Update user settings (partial merge into JSONB)."""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            raise EntityNotFoundException("User", str(user_id))

        current = user.settings or {}
        updates = request.model_dump(exclude_unset=True)
        current.update(updates)
        user.settings = current
        user.touch()

        updated = await self._user_repo.update(user)
        logger.info("user_settings_updated", user_id=str(user_id))
        return UserResponse.model_validate(updated)

    async def update_investment_profile(
        self, user_id: UUID, request: UpdateInvestmentProfileRequest
    ) -> UserResponse:
        """Update user investment profile (partial merge into JSONB)."""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            raise EntityNotFoundException("User", str(user_id))

        current = user.investment_profile or {}
        updates = request.model_dump(exclude_unset=True)
        current.update(updates)
        user.investment_profile = current
        user.touch()

        updated = await self._user_repo.update(user)
        logger.info("user_investment_profile_updated", user_id=str(user_id))
        return UserResponse.model_validate(updated)

    # =========================================================================
    # STATUS & ROLE MANAGEMENT
    # =========================================================================

    async def activate_user(self, user_id: UUID) -> UserResponse:
        """Activate a user account."""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            raise EntityNotFoundException("User", str(user_id))

        user.activate()
        updated = await self._user_repo.update(user)
        logger.info("user_activated", user_id=str(user_id))
        return UserResponse.model_validate(updated)

    async def suspend_user(self, user_id: UUID) -> UserResponse:
        """Suspend a user account."""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            raise EntityNotFoundException("User", str(user_id))

        user.suspend()
        updated = await self._user_repo.update(user)
        logger.info("user_suspended", user_id=str(user_id))
        return UserResponse.model_validate(updated)

    async def verify_email(self, user_id: UUID) -> UserResponse:
        """Mark user email as verified."""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            raise EntityNotFoundException("User", str(user_id))

        user.verify_email()
        updated = await self._user_repo.update(user)
        return UserResponse.model_validate(updated)

    async def record_login(self, user_id: UUID) -> UserResponse:
        """Record user login timestamp."""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            raise EntityNotFoundException("User", str(user_id))

        user.record_login()
        updated = await self._user_repo.update(user)
        return UserResponse.model_validate(updated)

    async def promote_to_parent(self, user_id: UUID) -> UserResponse:
        """Promote an adult user to parent role."""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            raise EntityNotFoundException("User", str(user_id))

        if user.role in [UserRole.CHILD, UserRole.TEEN]:
            raise InvalidEntityStateException("Cannot promote child/teen to parent")

        user.role = UserRole.PARENT
        user.touch()
        updated = await self._user_repo.update(user)
        logger.info("user_promoted_to_parent", user_id=str(user_id))
        return UserResponse.model_validate(updated)

    # =========================================================================
    # CHILDREN
    # =========================================================================

    async def get_children(self, parent_id: UUID) -> list[UserResponse]:
        """Get all children of a parent."""
        parent = await self._user_repo.get_by_id(parent_id)
        if not parent:
            raise EntityNotFoundException("User", str(parent_id))

        if parent.role not in [UserRole.PARENT, UserRole.ADULT]:
            raise InvalidEntityStateException("User is not a parent")

        children = await self._user_repo.get_children(parent_id)
        return [UserResponse.model_validate(c) for c in children]

    async def create_child_account(
        self, parent_id: UUID, request: CreateChildRequest
    ) -> UserResponse:
        """Create a child account under a parent."""
        parent = await self._user_repo.get_by_id(parent_id)
        if not parent:
            raise EntityNotFoundException("User", str(parent_id))

        if parent.role in [UserRole.CHILD, UserRole.TEEN]:
            raise InvalidEntityStateException("Child cannot create child accounts")

        # Calculate age
        now = datetime.now(timezone.utc)
        dob = request.date_of_birth
        age = now.year - dob.year - ((now.month, now.day) < (dob.month, dob.day))

        if age < 7 or age > 17:
            raise ValidationException("Child must be 7-17 years old")

        role = UserRole.CHILD if age < 13 else UserRole.TEEN

        # Generate email if not provided
        email = str(request.email) if request.email else f"child_{secrets.token_hex(4)}@smartvest.local"

        existing = await self._user_repo.get_by_email(email)
        if existing:
            raise DuplicateEntityException("User", "email", email)

        child = UserModel(
            email=email,
            full_name=request.full_name,
            role=role,
            date_of_birth=request.date_of_birth,
            parent_id=parent_id,
            status=AccountStatus.ACTIVE,  # Auto-activated for children
        )

        created = await self._user_repo.create(child)

        # Promote parent if currently ADULT
        if parent.role == UserRole.ADULT:
            parent.role = UserRole.PARENT
            parent.touch()
            await self._user_repo.update(parent)

        logger.info(
            "child_account_created",
            child_id=str(created.id),
            parent_id=str(parent_id),
        )
        return UserResponse.model_validate(created)

    # =========================================================================
    # DELETE
    # =========================================================================

    async def delete_user(self, user_id: UUID) -> bool:
        """Delete a user account."""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            raise EntityNotFoundException("User", str(user_id))

        children = await self._user_repo.get_children(user_id)
        if children:
            raise InvalidEntityStateException("Cannot delete user with linked children")

        result = await self._user_repo.delete(user_id)
        logger.info("user_deleted", user_id=str(user_id))
        return result

    # =========================================================================
    # HELPERS
    # =========================================================================

    @staticmethod
    def _to_detail_response(user: UserModel) -> UserDetailResponse:
        """Convert UserModel to UserDetailResponse with embedded JSONB fields."""
        settings_data = user.settings or {}
        profile_data = user.investment_profile or {}

        return UserDetailResponse(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            role=user.role,
            phone=user.phone,
            date_of_birth=user.date_of_birth,
            avatar_url=user.avatar_url,
            bio=user.bio,
            parent_id=user.parent_id,
            status=user.status,
            email_verified=user.email_verified,
            phone_verified=user.phone_verified,
            last_login_at=user.last_login_at,
            created_at=user.created_at,
            updated_at=user.updated_at,
            settings=UserSettingsResponse(**settings_data) if settings_data else UserSettingsResponse(),
            investment_profile=InvestmentProfileResponse(**profile_data) if profile_data else InvestmentProfileResponse(),
        )
