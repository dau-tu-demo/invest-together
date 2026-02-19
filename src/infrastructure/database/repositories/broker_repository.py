"""Broker account repository implementation using SQLAlchemy."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.models.broker import BrokerAccountModel


class BrokerAccountRepository:
    """SQLAlchemy implementation of BrokerAccountRepositoryProtocol."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, entity_id: UUID) -> BrokerAccountModel | None:
        """Get broker account by ID."""
        result = await self._session.execute(
            select(BrokerAccountModel).where(BrokerAccountModel.id == entity_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[BrokerAccountModel]:
        """Get all broker accounts with pagination."""
        result = await self._session.execute(
            select(BrokerAccountModel).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, **kwargs) -> BrokerAccountModel:
        """Create a new broker account."""
        account = BrokerAccountModel(**kwargs)
        self._session.add(account)
        await self._session.flush()
        return account

    async def update(self, entity_id: UUID, **kwargs) -> BrokerAccountModel | None:
        """Update a broker account."""
        account = await self.get_by_id(entity_id)
        if account is None:
            return None
        for key, value in kwargs.items():
            setattr(account, key, value)
        account.touch()
        await self._session.flush()
        return account

    async def delete(self, entity_id: UUID) -> bool:
        """Delete a broker account."""
        account = await self.get_by_id(entity_id)
        if account is None:
            return False
        await self._session.delete(account)
        await self._session.flush()
        return True

    async def exists(self, entity_id: UUID) -> bool:
        """Check if broker account exists."""
        result = await self._session.execute(
            select(BrokerAccountModel.id).where(BrokerAccountModel.id == entity_id)
        )
        return result.scalar_one_or_none() is not None

    async def get_by_user(self, user_id: UUID) -> list[BrokerAccountModel]:
        """Get all broker accounts for a user."""
        result = await self._session.execute(
            select(BrokerAccountModel).where(BrokerAccountModel.user_id == user_id)
        )
        return list(result.scalars().all())

    async def get_by_broker_id(self, broker_account_id: str) -> BrokerAccountModel | None:
        """Get broker account by its broker-side account ID."""
        result = await self._session.execute(
            select(BrokerAccountModel).where(
                BrokerAccountModel.broker_account_id == broker_account_id
            )
        )
        return result.scalar_one_or_none()
