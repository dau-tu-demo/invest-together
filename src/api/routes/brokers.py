"""
API Routes for Broker Accounts
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import List

from src.api.schemas import (
    ConnectBrokerRequest,
    PlaceOrderRequest,
    BrokerAccountResponse,
    PortfolioPositionResponse,
    StockQuoteResponse,
    OrderResultResponse,
    ApiResponse,
)
from src.api.dependencies import get_broker_service
from src.services.broker_service import BrokerIntegrationService
from src.core.interfaces import BrokerType, OrderSide, OrderType

router = APIRouter(prefix="/brokers", tags=["Brokers"])


@router.post("/{user_id}/connect", response_model=ApiResponse)
async def connect_broker(
    user_id: str,
    request: ConnectBrokerRequest,
    broker_service: BrokerIntegrationService = Depends(get_broker_service),
):
    """Connect a broker account for a user"""
    result = await broker_service.connect_broker(
        user_id=user_id,
        broker_type=BrokerType(request.broker_type.value),
        broker_account_id=request.broker_account_id,
        credentials=request.credentials,
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(
        data=result.value.to_dict(), message="Broker connected successfully"
    )


@router.post("/{account_id}/disconnect", response_model=ApiResponse)
async def disconnect_broker(
    account_id: str,
    broker_service: BrokerIntegrationService = Depends(get_broker_service),
):
    """Disconnect a broker account"""
    result = await broker_service.disconnect_broker(account_id)

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(message="Broker disconnected")


@router.post("/{account_id}/sync", response_model=ApiResponse)
async def sync_account(
    account_id: str,
    broker_service: BrokerIntegrationService = Depends(get_broker_service),
):
    """Sync account data from broker"""
    result = await broker_service.sync_account(account_id)

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(data=result.value.to_dict(), message="Account synced")


@router.get("/user/{user_id}", response_model=ApiResponse)
async def get_user_accounts(
    user_id: str, broker_service: BrokerIntegrationService = Depends(get_broker_service)
):
    """Get all broker accounts for a user"""
    accounts = await broker_service.get_user_accounts(user_id)
    return ApiResponse.ok(data=[a.to_dict() for a in accounts])


@router.get("/{account_id}/buying-power", response_model=ApiResponse)
async def get_buying_power(
    account_id: str,
    broker_service: BrokerIntegrationService = Depends(get_broker_service),
):
    """Get buying power for an account"""
    result = await broker_service.get_buying_power(account_id)

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(data={"buying_power": result.value})


@router.get("/{account_id}/portfolio", response_model=ApiResponse)
async def get_portfolio(
    account_id: str,
    broker_service: BrokerIntegrationService = Depends(get_broker_service),
):
    """Get portfolio positions for an account"""
    result = await broker_service.get_portfolio(account_id)

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(data=[p.to_dict() for p in result.value])


@router.get("/quotes/{symbol}", response_model=ApiResponse)
async def get_quote(
    symbol: str, broker_service: BrokerIntegrationService = Depends(get_broker_service)
):
    """Get stock quote"""
    result = await broker_service.get_quote(symbol)

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(data=result.value.to_dict())


@router.post("/quotes/batch", response_model=ApiResponse)
async def get_quotes(
    symbols: List[str],
    broker_service: BrokerIntegrationService = Depends(get_broker_service),
):
    """Get multiple stock quotes"""
    result = await broker_service.get_quotes(symbols)

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(data=[q.to_dict() for q in result.value])


@router.post("/{account_id}/orders", response_model=ApiResponse)
async def place_order(
    account_id: str,
    request: PlaceOrderRequest,
    broker_service: BrokerIntegrationService = Depends(get_broker_service),
):
    """Place an order"""
    result = await broker_service.place_order(
        account_id=account_id,
        symbol=request.symbol,
        side=OrderSide(request.side.value),
        quantity=request.quantity,
        order_type=OrderType(request.order_type.value),
        price=request.price,
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(
        data=result.value.to_dict(), message="Order placed successfully"
    )
