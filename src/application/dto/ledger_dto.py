"""Ledger DTOs - Request/Response models for Ledger operations."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


# ============================================================================
# REQUEST DTOs
# ============================================================================


class LedgerAllocationItem(BaseModel):
    """Single allocation item within a group order."""

    user_id: UUID
    quantity: int = Field(..., gt=0)
    price: float = Field(..., gt=0)


class RecordAllocationRequest(BaseModel):
    """Request to record order allocation across members."""

    symbol: str
    allocations: list[LedgerAllocationItem]
    order_id: str | None = None


class TransferOwnershipRequest(BaseModel):
    """Request to transfer virtual ownership between users."""

    from_user_id: UUID
    to_user_id: UUID
    symbol: str
    quantity: int = Field(..., gt=0)
    note: str | None = None


class GiftRequest(BaseModel):
    """Request to record a gift between users."""

    from_user_id: UUID | None = None
    to_user_id: UUID
    symbol: str
    quantity: int = Field(..., gt=0)
    price: float = Field(..., gt=0)
    note: str | None = None


class AddBalanceRequest(BaseModel):
    """Request to add virtual balance for a user."""

    user_id: UUID
    amount: float = Field(..., gt=0)
    note: str | None = None


# ============================================================================
# RESPONSE DTOs
# ============================================================================


class PositionResponse(BaseModel):
    """Virtual position response DTO."""

    model_config = {"from_attributes": True}

    id: UUID
    ledger_id: UUID
    user_id: UUID
    symbol: str
    quantity: int
    avg_price: float
    current_value: float
    virtual_balance: float
    created_at: datetime
    updated_at: datetime


class LedgerEntryResponse(BaseModel):
    """Ledger entry response DTO."""

    model_config = {"from_attributes": True}

    id: UUID
    ledger_id: UUID
    user_id: UUID
    entry_type: str
    symbol: str | None = None
    quantity: int
    price: float
    amount: float
    description: str | None = None
    created_at: datetime


class LedgerResponse(BaseModel):
    """Group ledger response DTO."""

    model_config = {"from_attributes": True}

    id: UUID
    group_id: UUID
    owner_broker_account_id: UUID
    created_at: datetime
    updated_at: datetime


class LedgerDetailResponse(LedgerResponse):
    """Detailed ledger response with positions and entries."""

    positions: list[PositionResponse] = []
    entries: list[LedgerEntryResponse] = []


class UserNAVResponse(BaseModel):
    """User NAV (Net Asset Value) response."""

    user_id: UUID
    group_id: UUID
    cash_balance: float
    positions: list[PositionResponse] = []
    total_market_value: float
    total_cost: float
    total_unrealized_pnl: float
    total_unrealized_pnl_percent: float
    total_nav: float
