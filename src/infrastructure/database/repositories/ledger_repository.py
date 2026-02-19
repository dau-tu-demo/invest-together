"""Ledger repository implementations using SQLAlchemy."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.models.ledger import (
    GroupLedgerModel,
    VirtualPositionModel,
    LedgerEntryModel,
)


class LedgerRepository:
    """SQLAlchemy implementation of LedgerRepositoryProtocol."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, entity_id: UUID) -> GroupLedgerModel | None:
        """Get ledger by ID."""
        result = await self._session.execute(
            select(GroupLedgerModel).where(GroupLedgerModel.id == entity_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[GroupLedgerModel]:
        """Get all ledgers with pagination."""
        result = await self._session.execute(
            select(GroupLedgerModel).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, **kwargs) -> GroupLedgerModel:
        """Create a new ledger."""
        ledger = GroupLedgerModel(**kwargs)
        self._session.add(ledger)
        await self._session.flush()
        return ledger

    async def update(self, entity_id: UUID, **kwargs) -> GroupLedgerModel | None:
        """Update a ledger."""
        ledger = await self.get_by_id(entity_id)
        if ledger is None:
            return None
        for key, value in kwargs.items():
            setattr(ledger, key, value)
        ledger.touch()
        await self._session.flush()
        return ledger

    async def delete(self, entity_id: UUID) -> bool:
        """Delete a ledger."""
        ledger = await self.get_by_id(entity_id)
        if ledger is None:
            return False
        await self._session.delete(ledger)
        await self._session.flush()
        return True

    async def exists(self, entity_id: UUID) -> bool:
        """Check if ledger exists."""
        result = await self._session.execute(
            select(GroupLedgerModel.id).where(GroupLedgerModel.id == entity_id)
        )
        return result.scalar_one_or_none() is not None

    async def get_by_group(self, group_id: UUID) -> GroupLedgerModel | None:
        """Get ledger for a group."""
        result = await self._session.execute(
            select(GroupLedgerModel).where(GroupLedgerModel.group_id == group_id)
        )
        return result.scalar_one_or_none()


class VirtualPositionRepository:
    """SQLAlchemy implementation of VirtualPositionRepositoryProtocol."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, entity_id: UUID) -> VirtualPositionModel | None:
        """Get position by ID."""
        result = await self._session.execute(
            select(VirtualPositionModel).where(VirtualPositionModel.id == entity_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[VirtualPositionModel]:
        """Get all positions with pagination."""
        result = await self._session.execute(
            select(VirtualPositionModel).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, **kwargs) -> VirtualPositionModel:
        """Create a new position."""
        position = VirtualPositionModel(**kwargs)
        self._session.add(position)
        await self._session.flush()
        return position

    async def update(self, entity_id: UUID, **kwargs) -> VirtualPositionModel | None:
        """Update a position."""
        position = await self.get_by_id(entity_id)
        if position is None:
            return None
        for key, value in kwargs.items():
            setattr(position, key, value)
        position.touch()
        await self._session.flush()
        return position

    async def delete(self, entity_id: UUID) -> bool:
        """Delete a position."""
        position = await self.get_by_id(entity_id)
        if position is None:
            return False
        await self._session.delete(position)
        await self._session.flush()
        return True

    async def exists(self, entity_id: UUID) -> bool:
        """Check if position exists."""
        result = await self._session.execute(
            select(VirtualPositionModel.id).where(VirtualPositionModel.id == entity_id)
        )
        return result.scalar_one_or_none() is not None

    async def get_by_ledger(self, ledger_id: UUID) -> list[VirtualPositionModel]:
        """Get all positions for a ledger."""
        result = await self._session.execute(
            select(VirtualPositionModel).where(
                VirtualPositionModel.ledger_id == ledger_id
            )
        )
        return list(result.scalars().all())

    async def get_by_ledger_and_user(
        self, ledger_id: UUID, user_id: UUID
    ) -> list[VirtualPositionModel]:
        """Get all positions for a user within a ledger."""
        result = await self._session.execute(
            select(VirtualPositionModel)
            .where(VirtualPositionModel.ledger_id == ledger_id)
            .where(VirtualPositionModel.user_id == user_id)
        )
        return list(result.scalars().all())

    async def get_by_ledger_user_symbol(
        self, ledger_id: UUID, user_id: UUID, symbol: str
    ) -> VirtualPositionModel | None:
        """Get a specific position."""
        result = await self._session.execute(
            select(VirtualPositionModel)
            .where(VirtualPositionModel.ledger_id == ledger_id)
            .where(VirtualPositionModel.user_id == user_id)
            .where(VirtualPositionModel.symbol == symbol)
        )
        return result.scalar_one_or_none()


class LedgerEntryRepository:
    """SQLAlchemy implementation of LedgerEntryRepositoryProtocol."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, entity_id: UUID) -> LedgerEntryModel | None:
        """Get entry by ID."""
        result = await self._session.execute(
            select(LedgerEntryModel).where(LedgerEntryModel.id == entity_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[LedgerEntryModel]:
        """Get all entries with pagination."""
        result = await self._session.execute(
            select(LedgerEntryModel)
            .offset(skip)
            .limit(limit)
            .order_by(LedgerEntryModel.created_at)
        )
        return list(result.scalars().all())

    async def create(self, **kwargs) -> LedgerEntryModel:
        """Create a new entry."""
        entry = LedgerEntryModel(**kwargs)
        self._session.add(entry)
        await self._session.flush()
        return entry

    async def update(self, entity_id: UUID, **kwargs) -> LedgerEntryModel | None:
        """Ledger entries are immutable. This is a no-op."""
        return await self.get_by_id(entity_id)

    async def delete(self, entity_id: UUID) -> bool:
        """Delete an entry."""
        entry = await self.get_by_id(entity_id)
        if entry is None:
            return False
        await self._session.delete(entry)
        await self._session.flush()
        return True

    async def exists(self, entity_id: UUID) -> bool:
        """Check if entry exists."""
        result = await self._session.execute(
            select(LedgerEntryModel.id).where(LedgerEntryModel.id == entity_id)
        )
        return result.scalar_one_or_none() is not None

    async def get_by_ledger(self, ledger_id: UUID) -> list[LedgerEntryModel]:
        """Get all entries for a ledger."""
        result = await self._session.execute(
            select(LedgerEntryModel)
            .where(LedgerEntryModel.ledger_id == ledger_id)
            .order_by(LedgerEntryModel.created_at)
        )
        return list(result.scalars().all())

    async def get_by_user(
        self, ledger_id: UUID, user_id: UUID
    ) -> list[LedgerEntryModel]:
        """Get all entries for a user within a ledger."""
        result = await self._session.execute(
            select(LedgerEntryModel)
            .where(LedgerEntryModel.ledger_id == ledger_id)
            .where(LedgerEntryModel.user_id == user_id)
            .order_by(LedgerEntryModel.created_at)
        )
        return list(result.scalars().all())
