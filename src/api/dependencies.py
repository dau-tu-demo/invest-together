"""Dependency Injection - Function-based DI chain with Annotated aliases.

Each dependency is a plain async function. FastAPI resolves them
via ``Depends()`` and ``Annotated[]`` type aliases.

Chain:  DB session → Repository → Service → Route handler
"""

from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.connection import get_db_session

# ---------------------------------------------------------------------------
# DB session alias
# ---------------------------------------------------------------------------

DbSession = Annotated[AsyncSession, Depends(get_db_session)]

# ---------------------------------------------------------------------------
# Repositories
# ---------------------------------------------------------------------------

from src.infrastructure.database.repositories.user_repository import UserRepository  # noqa: E402
from src.infrastructure.database.repositories.group_repository import (  # noqa: E402
    GroupRepository,
    GroupMemberRepository,
)
from src.infrastructure.database.repositories.broker_repository import BrokerAccountRepository  # noqa: E402
from src.infrastructure.database.repositories.ledger_repository import (  # noqa: E402
    LedgerRepository,
    VirtualPositionRepository,
    LedgerEntryRepository,
)


def get_user_repository(session: DbSession) -> UserRepository:
    return UserRepository(session)


def get_group_repository(session: DbSession) -> GroupRepository:
    return GroupRepository(session)


def get_group_member_repository(session: DbSession) -> GroupMemberRepository:
    return GroupMemberRepository(session)


def get_broker_account_repository(session: DbSession) -> BrokerAccountRepository:
    return BrokerAccountRepository(session)


def get_ledger_repository(session: DbSession) -> LedgerRepository:
    return LedgerRepository(session)


def get_position_repository(session: DbSession) -> VirtualPositionRepository:
    return VirtualPositionRepository(session)


def get_entry_repository(session: DbSession) -> LedgerEntryRepository:
    return LedgerEntryRepository(session)


# Annotated aliases for repositories
UserRepo = Annotated[UserRepository, Depends(get_user_repository)]
GroupRepo = Annotated[GroupRepository, Depends(get_group_repository)]
MemberRepo = Annotated[GroupMemberRepository, Depends(get_group_member_repository)]
BrokerRepo = Annotated[BrokerAccountRepository, Depends(get_broker_account_repository)]
LedgerRepo = Annotated[LedgerRepository, Depends(get_ledger_repository)]
PositionRepo = Annotated[VirtualPositionRepository, Depends(get_position_repository)]
EntryRepo = Annotated[LedgerEntryRepository, Depends(get_entry_repository)]

# ---------------------------------------------------------------------------
# Services
# ---------------------------------------------------------------------------

from src.application.services.user_service import UserService  # noqa: E402
from src.application.services.group_service import GroupService  # noqa: E402
from src.application.services.broker_service import BrokerService  # noqa: E402
from src.application.services.ledger_service import LedgerService  # noqa: E402


def get_user_service(user_repo: UserRepo) -> UserService:
    return UserService(user_repository=user_repo)


def get_group_service(
    group_repo: GroupRepo,
    member_repo: MemberRepo,
    user_repo: UserRepo,
) -> GroupService:
    return GroupService(
        group_repository=group_repo,
        member_repository=member_repo,
        user_repository=user_repo,
    )


def get_broker_service(broker_repo: BrokerRepo) -> BrokerService:
    return BrokerService(account_repository=broker_repo)


def get_ledger_service(
    ledger_repo: LedgerRepo,
    position_repo: PositionRepo,
    entry_repo: EntryRepo,
    group_repo: GroupRepo,
) -> LedgerService:
    return LedgerService(
        ledger_repository=ledger_repo,
        position_repository=position_repo,
        entry_repository=entry_repo,
        group_repository=group_repo,
    )


# Annotated aliases for services
UserSvc = Annotated[UserService, Depends(get_user_service)]
GroupSvc = Annotated[GroupService, Depends(get_group_service)]
BrokerSvc = Annotated[BrokerService, Depends(get_broker_service)]
LedgerSvc = Annotated[LedgerService, Depends(get_ledger_service)]

# ---------------------------------------------------------------------------
# Auth helper (simplified - replace with JWT in production)
# ---------------------------------------------------------------------------

from uuid import UUID  # noqa: E402
from fastapi import HTTPException  # noqa: E402


async def get_current_user_id(
    x_user_id: str | None = Header(None, alias="X-User-ID"),
) -> UUID:
    """Extract current user ID from header.

    In production, this would decode a JWT token.
    For development, we use the X-User-ID header.
    """
    if not x_user_id:
        raise HTTPException(status_code=401, detail="Missing X-User-ID header")
    try:
        return UUID(x_user_id)
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid X-User-ID format (expected UUID)")


CurrentUserId = Annotated[UUID, Depends(get_current_user_id)]
