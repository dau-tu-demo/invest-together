"""Broker API routes.

Endpoints:
- POST /brokers/connect                 - Connect broker account
- POST /brokers/{account_id}/disconnect - Disconnect broker account
- POST /brokers/{account_id}/sync       - Sync broker account
- GET  /brokers/user/{user_id}          - Get user's broker accounts
- GET  /brokers/{account_id}/buying-power - Get buying power
- GET  /brokers/{account_id}/portfolio  - Get portfolio
- GET  /brokers/quotes/{symbol}         - Get stock quote
- POST /brokers/{account_id}/orders     - Place order
"""

from uuid import UUID

from fastapi import APIRouter, Query

from src.api.dependencies import BrokerSvc, CurrentUserId
from src.application.dto.broker_dto import (
    BrokerAccountResponse,
    ConnectBrokerRequest,
    OrderResponse,
    PlaceOrderRequest,
    PortfolioResponse,
    QuoteResponse,
)

router = APIRouter(prefix="/brokers", tags=["Brokers"])


# =============================================================================
# CONNECT / DISCONNECT
# =============================================================================


@router.post("/connect", response_model=BrokerAccountResponse, status_code=201)
async def connect_broker(
    request: ConnectBrokerRequest,
    user_id: CurrentUserId,
    svc: BrokerSvc,
):
    """Connect a broker account for the current user."""
    return await svc.connect_broker(user_id, request)


@router.post("/{account_id}/disconnect", response_model=BrokerAccountResponse)
async def disconnect_broker(account_id: UUID, svc: BrokerSvc):
    """Disconnect a broker account."""
    return await svc.disconnect_broker(account_id)


@router.post("/{account_id}/sync", response_model=BrokerAccountResponse)
async def sync_account(account_id: UUID, svc: BrokerSvc):
    """Sync broker account data from broker."""
    return await svc.sync_account(account_id)


# =============================================================================
# READ
# =============================================================================


@router.get("/user/{user_id}", response_model=list[BrokerAccountResponse])
async def get_user_accounts(user_id: UUID, svc: BrokerSvc):
    """Get all broker accounts for a user."""
    return await svc.get_user_accounts(user_id)


@router.get("/{account_id}/buying-power")
async def get_buying_power(account_id: UUID, svc: BrokerSvc):
    """Get buying power for a broker account."""
    power = await svc.get_buying_power(account_id)
    return {"account_id": str(account_id), "buying_power": power}


@router.get("/{account_id}/portfolio", response_model=PortfolioResponse)
async def get_portfolio(account_id: UUID, svc: BrokerSvc):
    """Get portfolio for a broker account."""
    return await svc.get_portfolio(account_id)


# =============================================================================
# MARKET DATA
# =============================================================================


@router.get("/quotes/{symbol}", response_model=QuoteResponse)
async def get_quote(
    symbol: str,
    svc: BrokerSvc,
    broker_type: str = Query("mock"),
):
    """Get a stock quote."""
    return await svc.get_quote(symbol, broker_type)


@router.get("/quotes", response_model=list[QuoteResponse])
async def get_quotes(
    svc: BrokerSvc,
    symbols: str = Query(..., description="Comma-separated symbols"),
    broker_type: str = Query("mock"),
):
    """Get multiple stock quotes."""
    symbol_list = [s.strip() for s in symbols.split(",") if s.strip()]
    return await svc.get_quotes(symbol_list, broker_type)


# =============================================================================
# ORDERS
# =============================================================================


@router.post("/{account_id}/orders", response_model=OrderResponse, status_code=201)
async def place_order(
    account_id: UUID,
    request: PlaceOrderRequest,
    svc: BrokerSvc,
):
    """Place an order through a broker account."""
    return await svc.place_order(account_id, request)
