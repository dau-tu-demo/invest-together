"""Ledger API routes.

Endpoints:
- POST /ledger/{group_id}                      - Create ledger for group
- GET  /ledger/{group_id}                       - Get ledger summary
- GET  /ledger/{group_id}/detail                - Get ledger with entries/positions
- GET  /ledger/{group_id}/positions/{user_id}   - Get user positions
- GET  /ledger/{group_id}/balance/{user_id}     - Get user virtual balance
- POST /ledger/{group_id}/balance               - Add virtual balance
- POST /ledger/{group_id}/allocations           - Record allocation
- POST /ledger/{group_id}/transfers             - Transfer ownership
- POST /ledger/{group_id}/gifts                 - Record gift
- GET  /ledger/{group_id}/nav/{user_id}         - Calculate user NAV
"""

from uuid import UUID

from fastapi import APIRouter

from src.api.dependencies import LedgerSvc
from src.application.dto.ledger_dto import (
    AddBalanceRequest,
    GiftRequest,
    LedgerDetailResponse,
    LedgerResponse,
    PositionResponse,
    RecordAllocationRequest,
    TransferOwnershipRequest,
)

router = APIRouter(prefix="/ledger", tags=["Ledger"])


# =============================================================================
# CREATE
# =============================================================================


@router.post("/{group_id}", response_model=LedgerResponse, status_code=201)
async def create_ledger(
    group_id: UUID,
    owner_broker_account_id: UUID,
    svc: LedgerSvc,
):
    """Create a virtual ledger for a group."""
    return await svc.create_ledger(group_id, owner_broker_account_id)


# =============================================================================
# READ
# =============================================================================


@router.get("/{group_id}", response_model=LedgerResponse)
async def get_ledger(group_id: UUID, svc: LedgerSvc):
    """Get ledger summary for a group."""
    return await svc.get_ledger(group_id)


@router.get("/{group_id}/detail", response_model=LedgerDetailResponse)
async def get_ledger_detail(group_id: UUID, svc: LedgerSvc):
    """Get ledger with positions and entries."""
    return await svc.get_ledger_detail(group_id)


@router.get("/{group_id}/positions/{user_id}", response_model=list[PositionResponse])
async def get_user_positions(group_id: UUID, user_id: UUID, svc: LedgerSvc):
    """Get user's virtual positions in a group."""
    return await svc.get_user_positions(group_id, user_id)


@router.get("/{group_id}/balance/{user_id}")
async def get_virtual_balance(group_id: UUID, user_id: UUID, svc: LedgerSvc):
    """Get user's virtual cash balance in a group."""
    balance = await svc.get_virtual_balance(group_id, user_id)
    return {"user_id": str(user_id), "group_id": str(group_id), "balance": balance}


# =============================================================================
# OPERATIONS
# =============================================================================


@router.post("/{group_id}/balance")
async def add_virtual_balance(
    group_id: UUID,
    request: AddBalanceRequest,
    svc: LedgerSvc,
):
    """Add virtual balance for a user in a group."""
    new_balance = await svc.add_virtual_balance(group_id, request)
    return {"user_id": str(request.user_id), "new_balance": new_balance}


@router.post("/{group_id}/allocations", response_model=LedgerResponse)
async def record_allocation(
    group_id: UUID,
    request: RecordAllocationRequest,
    svc: LedgerSvc,
):
    """Record order allocation across group members."""
    return await svc.record_allocation(group_id, request)


@router.post("/{group_id}/transfers", response_model=LedgerResponse)
async def transfer_ownership(
    group_id: UUID,
    request: TransferOwnershipRequest,
    svc: LedgerSvc,
):
    """Transfer virtual ownership between users."""
    return await svc.transfer_ownership(group_id, request)


@router.post("/{group_id}/gifts", response_model=LedgerResponse)
async def record_gift(
    group_id: UUID,
    request: GiftRequest,
    svc: LedgerSvc,
):
    """Record a stock gift (Lì xì chứng khoán)."""
    return await svc.record_gift(group_id, request)


# =============================================================================
# NAV
# =============================================================================


@router.get("/{group_id}/nav/{user_id}")
async def calculate_nav(group_id: UUID, user_id: UUID, svc: LedgerSvc):
    """Calculate user's Net Asset Value in a group."""
    nav = await svc.calculate_user_nav(group_id, user_id)
    return {"user_id": str(user_id), "group_id": str(group_id), "nav": nav}
