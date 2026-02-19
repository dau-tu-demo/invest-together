"""Broker DTOs - Request/Response models for Broker operations."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


# ============================================================================
# REQUEST DTOs
# ============================================================================


class ConnectBrokerRequest(BaseModel):
    """Request to connect a broker account."""

    broker_type: str
    broker_account_id: str
    credentials: dict[str, Any] = Field(default_factory=dict)


class PlaceOrderRequest(BaseModel):
    """Request to place an order."""

    symbol: str = Field(..., min_length=1, max_length=10)
    side: str
    quantity: int = Field(..., gt=0)
    order_type: str = Field(default="limit")
    price: float | None = Field(None, gt=0)


# ============================================================================
# RESPONSE DTOs
# ============================================================================


class BrokerAccountResponse(BaseModel):
    """Broker account response DTO."""

    model_config = {"from_attributes": True}

    id: UUID
    user_id: UUID
    broker_type: str
    broker_account_id: str
    account_name: str | None = None
    connection_status: str
    buying_power: float
    last_sync_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class PortfolioPositionResponse(BaseModel):
    """Portfolio position within a broker account."""

    symbol: str
    quantity: int
    avg_cost: float
    current_price: float
    market_value: float
    unrealized_pnl: float
    unrealized_pnl_percent: float


class PortfolioResponse(BaseModel):
    """Portfolio response DTO."""

    account_id: UUID
    positions: list[PortfolioPositionResponse] = []
    total_market_value: float = 0.0
    buying_power: float = 0.0


class QuoteResponse(BaseModel):
    """Stock quote response DTO."""

    symbol: str
    price: float
    open: float
    high: float
    low: float
    volume: int
    change: float
    change_percent: float
    timestamp: datetime


class OrderResponse(BaseModel):
    """Order result response DTO."""

    order_id: str
    status: str
    filled_quantity: int
    filled_price: float | None = None
    message: str | None = None
    executed_at: datetime | None = None
