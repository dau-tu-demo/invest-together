"""User repository implementation using SQLAlchemy."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.infrastructure.database.models.user import UserModel


class UserRepository:
    """SQLAlchemy implementation of UserRepositoryProtocol."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, entity_id: UUID) -> UserModel | None:
        """Get user by ID."""
        result = await self._session.execute(
            select(UserModel).where(UserModel.id == entity_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[UserModel]:
        """Get all users with pagination."""
        result = await self._session.execute(
            select(UserModel).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, **kwargs) -> UserModel:
        """Create a new user."""
        user = UserModel(**kwargs)
        self._session.add(user)
        await self._session.flush()
        return user

    async def update(self, entity_id: UUID, **kwargs) -> UserModel | None:
        """Update an existing user."""
        user = await self.get_by_id(entity_id)
        if user is None:
            return None
        for key, value in kwargs.items():
            setattr(user, key, value)
        user.touch()
        await self._session.flush()
        return user

    async def delete(self, entity_id: UUID) -> bool:
        """Delete a user by ID."""
        user = await self.get_by_id(entity_id)
        if user is None:
            return False
        await self._session.delete(user)
        await self._session.flush()
        return True

    async def exists(self, entity_id: UUID) -> bool:
        """Check if a user exists."""
        result = await self._session.execute(
            select(UserModel.id).where(UserModel.id == entity_id)
        )
        return result.scalar_one_or_none() is not None

    async def get_by_email(self, email: str) -> UserModel | None:
        """Get user by email address."""
        result = await self._session.execute(
            select(UserModel).where(UserModel.email == email)
        )
        return result.scalar_one_or_none()

    async def get_children(self, parent_id: UUID) -> list[UserModel]:
        """Get all children of a parent user."""
        result = await self._session.execute(
            select(UserModel).where(UserModel.parent_id == parent_id)
        )
        return list(result.scalars().all())
