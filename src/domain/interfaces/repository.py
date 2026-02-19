"""Concrete repository protocol definitions for SmartVest entities."""

from typing import Protocol, runtime_checkable
from uuid import UUID

from src.domain.interfaces.base_repository import CRUDRepositoryProtocol
from src.infrastructure.database.models.user import UserModel
from src.infrastructure.database.models.group import GroupModel, GroupMemberModel
from src.infrastructure.database.models.broker import BrokerAccountModel
from src.infrastructure.database.models.ledger import (
    GroupLedgerModel,
    VirtualPositionModel,
    LedgerEntryModel,
)


# ============================================================================
# USER REPOSITORIES
# ============================================================================


@runtime_checkable
class UserRepositoryProtocol(CRUDRepositoryProtocol[UserModel], Protocol):
    """Protocol for User repository."""

    async def get_by_email(self, email: str) -> UserModel | None:
        """Get user by email address."""
        ...

    async def get_children(self, parent_id: UUID) -> list[UserModel]:
        """Get all children of a parent user."""
        ...


# ============================================================================
# GROUP REPOSITORIES
# ============================================================================


@runtime_checkable
class GroupRepositoryProtocol(CRUDRepositoryProtocol[GroupModel], Protocol):
    """Protocol for Group repository."""

    async def get_by_user(self, user_id: UUID) -> list[GroupModel]:
        """Get all groups a user belongs to."""
        ...


@runtime_checkable
class GroupMemberRepositoryProtocol(CRUDRepositoryProtocol[GroupMemberModel], Protocol):
    """Protocol for GroupMember repository."""

    async def get_by_group(self, group_id: UUID) -> list[GroupMemberModel]:
        """Get all members of a group."""
        ...

    async def get_by_group_and_user(
        self, group_id: UUID, user_id: UUID
    ) -> GroupMemberModel | None:
        """Get a specific group member."""
        ...

    async def get_by_user(self, user_id: UUID) -> list[GroupMemberModel]:
        """Get all memberships for a user."""
        ...


# ============================================================================
# BROKER REPOSITORIES
# ============================================================================


@runtime_checkable
class BrokerAccountRepositoryProtocol(CRUDRepositoryProtocol[BrokerAccountModel], Protocol):
    """Protocol for BrokerAccount repository."""

    async def get_by_user(self, user_id: UUID) -> list[BrokerAccountModel]:
        """Get all broker accounts for a user."""
        ...

    async def get_by_broker_id(self, broker_account_id: str) -> BrokerAccountModel | None:
        """Get broker account by its broker-side account ID."""
        ...


# ============================================================================
# LEDGER REPOSITORIES
# ============================================================================


@runtime_checkable
class LedgerRepositoryProtocol(CRUDRepositoryProtocol[GroupLedgerModel], Protocol):
    """Protocol for GroupLedger repository."""

    async def get_by_group(self, group_id: UUID) -> GroupLedgerModel | None:
        """Get ledger for a group."""
        ...


@runtime_checkable
class VirtualPositionRepositoryProtocol(CRUDRepositoryProtocol[VirtualPositionModel], Protocol):
    """Protocol for VirtualPosition repository."""

    async def get_by_ledger(self, ledger_id: UUID) -> list[VirtualPositionModel]:
        """Get all positions for a ledger."""
        ...

    async def get_by_ledger_and_user(
        self, ledger_id: UUID, user_id: UUID
    ) -> list[VirtualPositionModel]:
        """Get all positions for a user within a ledger."""
        ...

    async def get_by_ledger_user_symbol(
        self, ledger_id: UUID, user_id: UUID, symbol: str
    ) -> VirtualPositionModel | None:
        """Get a specific position."""
        ...


@runtime_checkable
class LedgerEntryRepositoryProtocol(CRUDRepositoryProtocol[LedgerEntryModel], Protocol):
    """Protocol for LedgerEntry repository."""

    async def get_by_ledger(self, ledger_id: UUID) -> list[LedgerEntryModel]:
        """Get all entries for a ledger."""
        ...

    async def get_by_user(
        self, ledger_id: UUID, user_id: UUID
    ) -> list[LedgerEntryModel]:
        """Get all entries for a user within a ledger."""
        ...
