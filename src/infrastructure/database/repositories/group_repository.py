"""Group and GroupMember repository implementations using SQLAlchemy."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.infrastructure.database.models.group import GroupModel, GroupMemberModel


class GroupRepository:
    """SQLAlchemy implementation of GroupRepositoryProtocol."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, entity_id: UUID) -> GroupModel | None:
        """Get group by ID."""
        result = await self._session.execute(
            select(GroupModel).where(GroupModel.id == entity_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[GroupModel]:
        """Get all groups with pagination."""
        result = await self._session.execute(
            select(GroupModel).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, **kwargs) -> GroupModel:
        """Create a new group."""
        group = GroupModel(**kwargs)
        self._session.add(group)
        await self._session.flush()
        return group

    async def update(self, entity_id: UUID, **kwargs) -> GroupModel | None:
        """Update an existing group."""
        group = await self.get_by_id(entity_id)
        if group is None:
            return None
        for key, value in kwargs.items():
            setattr(group, key, value)
        group.touch()
        await self._session.flush()
        return group

    async def delete(self, entity_id: UUID) -> bool:
        """Delete a group."""
        group = await self.get_by_id(entity_id)
        if group is None:
            return False
        await self._session.delete(group)
        await self._session.flush()
        return True

    async def exists(self, entity_id: UUID) -> bool:
        """Check if group exists."""
        result = await self._session.execute(
            select(GroupModel.id).where(GroupModel.id == entity_id)
        )
        return result.scalar_one_or_none() is not None

    async def get_by_user(self, user_id: UUID) -> list[GroupModel]:
        """Get all groups a user belongs to."""
        result = await self._session.execute(
            select(GroupModel)
            .join(GroupMemberModel, GroupMemberModel.group_id == GroupModel.id)
            .where(GroupMemberModel.user_id == user_id)
            .where(GroupMemberModel.is_active == True)
        )
        return list(result.scalars().all())


class GroupMemberRepository:
    """SQLAlchemy implementation of GroupMemberRepositoryProtocol."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, entity_id: UUID) -> GroupMemberModel | None:
        """Get group member by ID."""
        result = await self._session.execute(
            select(GroupMemberModel).where(GroupMemberModel.id == entity_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[GroupMemberModel]:
        """Get all group members with pagination."""
        result = await self._session.execute(
            select(GroupMemberModel).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, **kwargs) -> GroupMemberModel:
        """Create a new group member."""
        member = GroupMemberModel(**kwargs)
        self._session.add(member)
        await self._session.flush()
        return member

    async def update(self, entity_id: UUID, **kwargs) -> GroupMemberModel | None:
        """Update a group member."""
        member = await self.get_by_id(entity_id)
        if member is None:
            return None
        for key, value in kwargs.items():
            setattr(member, key, value)
        await self._session.flush()
        return member

    async def delete(self, entity_id: UUID) -> bool:
        """Delete a group member."""
        member = await self.get_by_id(entity_id)
        if member is None:
            return False
        await self._session.delete(member)
        await self._session.flush()
        return True

    async def exists(self, entity_id: UUID) -> bool:
        """Check if group member exists."""
        result = await self._session.execute(
            select(GroupMemberModel.id).where(GroupMemberModel.id == entity_id)
        )
        return result.scalar_one_or_none() is not None

    async def get_by_group(self, group_id: UUID) -> list[GroupMemberModel]:
        """Get all members of a group."""
        result = await self._session.execute(
            select(GroupMemberModel)
            .where(GroupMemberModel.group_id == group_id)
            .where(GroupMemberModel.is_active == True)
        )
        return list(result.scalars().all())

    async def get_by_group_and_user(
        self, group_id: UUID, user_id: UUID
    ) -> GroupMemberModel | None:
        """Get a specific group member."""
        result = await self._session.execute(
            select(GroupMemberModel)
            .where(GroupMemberModel.group_id == group_id)
            .where(GroupMemberModel.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_by_user(self, user_id: UUID) -> list[GroupMemberModel]:
        """Get all memberships for a user."""
        result = await self._session.execute(
            select(GroupMemberModel)
            .where(GroupMemberModel.user_id == user_id)
            .where(GroupMemberModel.is_active == True)
        )
        return list(result.scalars().all())
