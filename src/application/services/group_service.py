"""Group Service - Application layer for group management.

Ports business logic from the old GroupService, now working directly
with SQLAlchemy models and raising domain exceptions instead of Result.
"""

from uuid import UUID

import structlog

from src.application.dto.group_dto import (
    AddMemberRequest,
    CreateGroupRequest,
    GroupDetailResponse,
    GroupMemberResponse,
    GroupResponse,
    SetDailyLimitRequest,
    UpdateGroupSettingsRequest,
)
from src.core.exceptions import (
    DuplicateEntityException,
    EntityNotFoundException,
    InvalidEntityStateException,
    NotGroupOwnerError,
    ValidationException,
)
from src.domain.interfaces.repository import (
    GroupMemberRepositoryProtocol,
    GroupRepositoryProtocol,
    UserRepositoryProtocol,
)
from src.infrastructure.database.models.enums import GroupType, MemberRole, UserRole
from src.infrastructure.database.models.group import GroupMemberModel, GroupModel

logger = structlog.get_logger(__name__)


class GroupService:
    """Service for group management."""

    def __init__(
        self,
        group_repository: GroupRepositoryProtocol,
        member_repository: GroupMemberRepositoryProtocol,
        user_repository: UserRepositoryProtocol,
    ) -> None:
        self._group_repo = group_repository
        self._member_repo = member_repository
        self._user_repo = user_repository

    # =========================================================================
    # CREATE
    # =========================================================================

    async def create_group(self, request: CreateGroupRequest) -> GroupResponse:
        """Create a new investment group."""
        # Validate owner exists
        owner = await self._user_repo.get_by_id(request.owner_id)
        if not owner:
            raise EntityNotFoundException("User", str(request.owner_id))

        group = GroupModel(
            name=request.name,
            group_type=request.group_type,
            owner_id=request.owner_id,
            description=request.description,
            settings=request.settings.model_dump() if request.settings else {},
        )

        created = await self._group_repo.create(group)

        # Add owner as first member with OWNER role
        owner_member = GroupMemberModel(
            group_id=created.id,
            user_id=request.owner_id,
            role=MemberRole.OWNER,
            allocation_percent=1.0,
            is_active=True,
        )
        await self._member_repo.create(owner_member)

        logger.info("group_created", group_id=str(created.id), owner_id=str(request.owner_id))
        return GroupResponse.model_validate(created)

    # =========================================================================
    # READ
    # =========================================================================

    async def get_group(self, group_id: UUID) -> GroupDetailResponse:
        """Get group by ID with members."""
        group = await self._group_repo.get_by_id(group_id)
        if not group:
            raise EntityNotFoundException("Group", str(group_id))

        members = await self._member_repo.get_by_group(group_id)
        active_members = [m for m in members if m.is_active]

        return GroupDetailResponse(
            id=group.id,
            name=group.name,
            group_type=group.group_type,
            owner_id=group.owner_id,
            description=group.description,
            is_active=group.is_active,
            settings=group.settings,
            created_at=group.created_at,
            updated_at=group.updated_at,
            members=[GroupMemberResponse.model_validate(m) for m in active_members],
            member_count=len(active_members),
        )

    async def get_user_groups(self, user_id: UUID) -> list[GroupResponse]:
        """Get all groups a user belongs to."""
        groups = await self._group_repo.get_by_user(user_id)
        return [GroupResponse.model_validate(g) for g in groups]

    async def get_group_members(self, group_id: UUID) -> list[GroupMemberResponse]:
        """Get all active members of a group."""
        group = await self._group_repo.get_by_id(group_id)
        if not group:
            raise EntityNotFoundException("Group", str(group_id))

        members = await self._member_repo.get_by_group(group_id)
        active = [m for m in members if m.is_active]
        return [GroupMemberResponse.model_validate(m) for m in active]

    # =========================================================================
    # MEMBERSHIP
    # =========================================================================

    async def add_member(
        self, group_id: UUID, request: AddMemberRequest
    ) -> GroupMemberResponse:
        """Add a member to a group."""
        group = await self._group_repo.get_by_id(group_id)
        if not group:
            raise EntityNotFoundException("Group", str(group_id))

        user = await self._user_repo.get_by_id(request.user_id)
        if not user:
            raise EntityNotFoundException("User", str(request.user_id))

        # Check for duplicate membership
        existing = await self._member_repo.get_by_group_and_user(group_id, request.user_id)
        if existing and existing.is_active:
            raise DuplicateEntityException("GroupMember", "user_id", str(request.user_id))

        # Determine role
        role = request.role
        if group.group_type == GroupType.FAMILY and user.is_child:
            role = MemberRole.CHILD

        member = GroupMemberModel(
            group_id=group_id,
            user_id=request.user_id,
            role=role,
            allocation_percent=request.allocation_percent,
            is_active=True,
        )

        created = await self._member_repo.create(member)
        group.touch()
        await self._group_repo.update(group)

        logger.info(
            "member_added",
            group_id=str(group_id),
            user_id=str(request.user_id),
            role=role,
        )
        return GroupMemberResponse.model_validate(created)

    async def remove_member(self, group_id: UUID, user_id: UUID) -> bool:
        """Remove (deactivate) a member from a group."""
        member = await self._member_repo.get_by_group_and_user(group_id, user_id)
        if not member:
            raise EntityNotFoundException("GroupMember", f"{group_id}/{user_id}")

        group = await self._group_repo.get_by_id(group_id)
        if group and group.owner_id == user_id:
            raise InvalidEntityStateException("Cannot remove group owner")

        member.is_active = False
        await self._member_repo.update(member)

        if group:
            group.touch()
            await self._group_repo.update(group)

        logger.info("member_removed", group_id=str(group_id), user_id=str(user_id))
        return True

    # =========================================================================
    # UPDATES
    # =========================================================================

    async def update_settings(
        self, group_id: UUID, request: UpdateGroupSettingsRequest
    ) -> GroupResponse:
        """Update group settings (partial merge into JSONB)."""
        group = await self._group_repo.get_by_id(group_id)
        if not group:
            raise EntityNotFoundException("Group", str(group_id))

        current = group.settings or {}
        updates = request.model_dump(exclude_unset=True)
        current.update(updates)
        group.settings = current
        group.touch()

        updated = await self._group_repo.update(group)
        logger.info("group_settings_updated", group_id=str(group_id))
        return GroupResponse.model_validate(updated)

    async def link_broker_account(
        self, group_id: UUID, user_id: UUID, broker_account_id: UUID
    ) -> GroupMemberResponse:
        """Link a broker account to a group member."""
        member = await self._member_repo.get_by_group_and_user(group_id, user_id)
        if not member:
            raise EntityNotFoundException("GroupMember", f"{group_id}/{user_id}")

        member.broker_account_id = broker_account_id
        updated = await self._member_repo.update(member)
        logger.info(
            "broker_linked",
            group_id=str(group_id),
            user_id=str(user_id),
            broker_account_id=str(broker_account_id),
        )
        return GroupMemberResponse.model_validate(updated)

    async def set_child_daily_limit(
        self, group_id: UUID, child_id: UUID, request: SetDailyLimitRequest
    ) -> GroupMemberResponse:
        """Set daily spending limit for a child member."""
        member = await self._member_repo.get_by_group_and_user(group_id, child_id)
        if not member:
            raise EntityNotFoundException("GroupMember", f"{group_id}/{child_id}")

        if member.role != MemberRole.CHILD:
            raise InvalidEntityStateException("User is not a child member")

        member.daily_limit = request.daily_limit
        updated = await self._member_repo.update(member)
        logger.info(
            "child_daily_limit_set",
            group_id=str(group_id),
            child_id=str(child_id),
            limit=request.daily_limit,
        )
        return GroupMemberResponse.model_validate(updated)
