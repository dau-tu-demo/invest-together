"""
API Routes for Virtual Ledger
"""

from fastapi import APIRouter, HTTPException, Depends

from src.api.schemas import (
    RecordAllocationRequest,
    TransferOwnershipRequest,
    RecordGiftRequest,
    AddBalanceRequest,
    LedgerSummaryResponse,
    UserNAVResponse,
    ApiResponse,
)
from src.api.dependencies import get_ledger_service, get_broker_service
from src.services.ledger_service import VirtualLedgerService
from src.services.broker_service import BrokerIntegrationService
from src.domain.ledger import LedgerAllocation

router = APIRouter(prefix="/ledger", tags=["Virtual Ledger"])


@router.post("/{group_id}/create", response_model=ApiResponse)
async def create_ledger(
    group_id: str,
    broker_account_id: str,
    ledger_service: VirtualLedgerService = Depends(get_ledger_service),
):
    """Create a virtual ledger for a group"""
    result = await ledger_service.create_ledger_for_group(
        group_id=group_id, owner_broker_account_id=broker_account_id
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(data=result.value.get_summary(), message="Ledger created")


@router.get("/{group_id}", response_model=ApiResponse)
async def get_ledger(
    group_id: str, ledger_service: VirtualLedgerService = Depends(get_ledger_service)
):
    """Get ledger summary for a group"""
    result = await ledger_service.get_group_summary(group_id)

    if result.is_failure:
        raise HTTPException(status_code=404, detail=result.error)

    return ApiResponse.ok(data=result.value)


@router.get("/{group_id}/users/{user_id}/positions", response_model=ApiResponse)
async def get_user_positions(
    group_id: str,
    user_id: str,
    ledger_service: VirtualLedgerService = Depends(get_ledger_service),
):
    """Get user's virtual positions in a group"""
    result = await ledger_service.get_user_positions(user_id, group_id)

    if result.is_failure:
        raise HTTPException(status_code=404, detail=result.error)

    return ApiResponse.ok(data=[p.to_dict() for p in result.value])


@router.get("/{group_id}/users/{user_id}/balance", response_model=ApiResponse)
async def get_user_balance(
    group_id: str,
    user_id: str,
    ledger_service: VirtualLedgerService = Depends(get_ledger_service),
):
    """Get user's virtual cash balance in a group"""
    result = await ledger_service.get_virtual_balance(user_id, group_id)

    if result.is_failure:
        raise HTTPException(status_code=404, detail=result.error)

    return ApiResponse.ok(data={"balance": result.value})


@router.post("/{group_id}/balance", response_model=ApiResponse)
async def add_balance(
    group_id: str,
    request: AddBalanceRequest,
    ledger_service: VirtualLedgerService = Depends(get_ledger_service),
):
    """Add to user's virtual cash balance"""
    result = await ledger_service.add_virtual_balance(
        user_id=request.user_id,
        group_id=group_id,
        amount=request.amount,
        note=request.note,
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(data={"new_balance": result.value}, message="Balance added")


@router.post("/{group_id}/allocate", response_model=ApiResponse)
async def record_allocation(
    group_id: str,
    request: RecordAllocationRequest,
    ledger_service: VirtualLedgerService = Depends(get_ledger_service),
):
    """Record allocation of shares after order execution"""
    allocations = [
        LedgerAllocation(user_id=a.user_id, quantity=a.quantity, price=a.price)
        for a in request.allocations
    ]

    result = await ledger_service.record_order_allocation(
        group_id=group_id,
        symbol=request.symbol,
        allocations=allocations,
        order_id=request.order_id,
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(
        data=result.value.get_summary(), message="Allocation recorded"
    )


@router.post("/{group_id}/transfer", response_model=ApiResponse)
async def transfer_ownership(
    group_id: str,
    request: TransferOwnershipRequest,
    ledger_service: VirtualLedgerService = Depends(get_ledger_service),
):
    """Transfer virtual ownership between users"""
    result = await ledger_service.transfer_ownership(
        group_id=group_id,
        from_user_id=request.from_user_id,
        to_user_id=request.to_user_id,
        symbol=request.symbol,
        quantity=request.quantity,
        note=request.note,
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(message="Transfer completed")


@router.post("/{group_id}/gift", response_model=ApiResponse)
async def record_gift(
    group_id: str,
    request: RecordGiftRequest,
    ledger_service: VirtualLedgerService = Depends(get_ledger_service),
):
    """Record a stock gift (Lì xì chứng khoán)"""
    result = await ledger_service.record_gift(
        group_id=group_id,
        to_user_id=request.to_user_id,
        symbol=request.symbol,
        quantity=request.quantity,
        price=request.price,
        from_user_id=request.from_user_id,
        note=request.note,
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(message="Gift recorded")


@router.get("/{group_id}/users/{user_id}/nav", response_model=ApiResponse)
async def get_user_nav(
    group_id: str,
    user_id: str,
    ledger_service: VirtualLedgerService = Depends(get_ledger_service),
    broker_service: BrokerIntegrationService = Depends(get_broker_service),
):
    """Calculate NAV for a user in a group"""
    # Get user positions
    positions_result = await ledger_service.get_user_positions(user_id, group_id)
    if positions_result.is_failure:
        raise HTTPException(status_code=404, detail=positions_result.error)

    # Get current prices for all symbols
    symbols = [p.symbol for p in positions_result.value]
    current_prices = {}

    if symbols:
        quotes_result = await broker_service.get_quotes(symbols)
        if quotes_result.is_success:
            for quote in quotes_result.value:
                current_prices[quote.symbol] = quote.price

    # Calculate NAV
    result = await ledger_service.calculate_user_nav(user_id, group_id, current_prices)

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(data=result.value)
