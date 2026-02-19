"""Ledger Service - Application layer for virtual ledger management.

Ports business logic from the old VirtualLedgerService, now working
directly with SQLAlchemy models and raising domain exceptions.
"""

from uuid import UUID

import structlog

from src.application.dto.ledger_dto import (
    AddBalanceRequest,
    GiftRequest,
    LedgerDetailResponse,
    LedgerEntryResponse,
    LedgerResponse,
    PositionResponse,
    RecordAllocationRequest,
    TransferOwnershipRequest,
    UserNAVResponse,
)
from src.core.exceptions import (
    DuplicateEntityException,
    EntityNotFoundException,
    InsufficientVirtualBalanceError,
    PositionNotFoundError,
    ValidationException,
)
from src.domain.interfaces.repository import (
    GroupRepositoryProtocol,
    LedgerEntryRepositoryProtocol,
    LedgerRepositoryProtocol,
    VirtualPositionRepositoryProtocol,
)
from src.infrastructure.database.models.enums import LedgerEntryType
from src.infrastructure.database.models.ledger import (
    GroupLedgerModel,
    LedgerEntryModel,
    VirtualPositionModel,
)

logger = structlog.get_logger(__name__)


class LedgerService:
    """Service for managing virtual ownership ledger."""

    def __init__(
        self,
        ledger_repository: LedgerRepositoryProtocol,
        position_repository: VirtualPositionRepositoryProtocol,
        entry_repository: LedgerEntryRepositoryProtocol,
        group_repository: GroupRepositoryProtocol,
    ) -> None:
        self._ledger_repo = ledger_repository
        self._position_repo = position_repository
        self._entry_repo = entry_repository
        self._group_repo = group_repository

    # =========================================================================
    # CREATE
    # =========================================================================

    async def create_ledger(
        self, group_id: UUID, owner_broker_account_id: UUID
    ) -> LedgerResponse:
        """Create a virtual ledger for a group."""
        # Validate group exists
        group = await self._group_repo.get_by_id(group_id)
        if not group:
            raise EntityNotFoundException("Group", str(group_id))

        # Check for existing ledger
        existing = await self._ledger_repo.get_by_group(group_id)
        if existing:
            raise DuplicateEntityException("GroupLedger", "group_id", str(group_id))

        ledger = GroupLedgerModel(
            group_id=group_id,
            owner_broker_account_id=owner_broker_account_id,
        )

        created = await self._ledger_repo.create(ledger)
        logger.info("ledger_created", ledger_id=str(created.id), group_id=str(group_id))
        return LedgerResponse.model_validate(created)

    # =========================================================================
    # READ
    # =========================================================================

    async def get_ledger(self, group_id: UUID) -> LedgerResponse:
        """Get ledger for a group."""
        ledger = await self._ledger_repo.get_by_group(group_id)
        if not ledger:
            raise EntityNotFoundException("GroupLedger", str(group_id))
        return LedgerResponse.model_validate(ledger)

    async def get_ledger_detail(self, group_id: UUID) -> LedgerDetailResponse:
        """Get ledger with all positions and entries."""
        ledger = await self._ledger_repo.get_by_group(group_id)
        if not ledger:
            raise EntityNotFoundException("GroupLedger", str(group_id))

        positions = await self._position_repo.get_by_ledger(ledger.id)
        entries = await self._entry_repo.get_by_ledger(ledger.id)

        return LedgerDetailResponse(
            id=ledger.id,
            group_id=ledger.group_id,
            owner_broker_account_id=ledger.owner_broker_account_id,
            created_at=ledger.created_at,
            updated_at=ledger.updated_at,
            positions=[PositionResponse.model_validate(p) for p in positions],
            entries=[LedgerEntryResponse.model_validate(e) for e in entries],
        )

    async def get_user_positions(
        self, group_id: UUID, user_id: UUID
    ) -> list[PositionResponse]:
        """Get user's virtual positions in a group."""
        ledger = await self._ledger_repo.get_by_group(group_id)
        if not ledger:
            raise EntityNotFoundException("GroupLedger", str(group_id))

        positions = await self._position_repo.get_by_ledger_and_user(ledger.id, user_id)
        return [PositionResponse.model_validate(p) for p in positions]

    async def get_virtual_balance(self, group_id: UUID, user_id: UUID) -> float:
        """Get user's virtual cash balance in a group.

        Virtual balance is stored per-user on VirtualPositionModel rows
        (one row per symbol). We return the balance from the first
        position for the user, or 0.0 if no positions exist.
        """
        ledger = await self._ledger_repo.get_by_group(group_id)
        if not ledger:
            raise EntityNotFoundException("GroupLedger", str(group_id))

        positions = await self._position_repo.get_by_ledger_and_user(ledger.id, user_id)
        if positions:
            return positions[0].virtual_balance
        return 0.0

    # =========================================================================
    # BALANCE OPERATIONS
    # =========================================================================

    async def add_virtual_balance(
        self, group_id: UUID, request: AddBalanceRequest
    ) -> float:
        """Add to user's virtual cash balance."""
        ledger = await self._ledger_repo.get_by_group(group_id)
        if not ledger:
            raise EntityNotFoundException("GroupLedger", str(group_id))

        # Find or create a position row for the user (use "__CASH__" as a sentinel symbol)
        position = await self._position_repo.get_by_ledger_user_symbol(
            ledger.id, request.user_id, "__CASH__"
        )
        if not position:
            position = VirtualPositionModel(
                ledger_id=ledger.id,
                user_id=request.user_id,
                symbol="__CASH__",
                quantity=0,
                avg_price=0.0,
                current_value=0.0,
                virtual_balance=0.0,
            )
            position = await self._position_repo.create(position)

        position.virtual_balance += request.amount
        position.touch()
        await self._position_repo.update(position)

        # Record ledger entry
        entry = LedgerEntryModel(
            ledger_id=ledger.id,
            user_id=request.user_id,
            entry_type=LedgerEntryType.DEPOSIT,
            quantity=0,
            price=0.0,
            amount=request.amount,
            description=request.note or "Virtual balance added",
        )
        await self._entry_repo.create(entry)

        ledger.touch()
        await self._ledger_repo.update(ledger)

        logger.info(
            "virtual_balance_added",
            group_id=str(group_id),
            user_id=str(request.user_id),
            amount=request.amount,
        )
        return position.virtual_balance

    # =========================================================================
    # ALLOCATION
    # =========================================================================

    async def record_allocation(
        self, group_id: UUID, request: RecordAllocationRequest
    ) -> LedgerResponse:
        """Record order allocation across members."""
        ledger = await self._ledger_repo.get_by_group(group_id)
        if not ledger:
            raise EntityNotFoundException("GroupLedger", str(group_id))

        for alloc in request.allocations:
            # Update or create position
            position = await self._position_repo.get_by_ledger_user_symbol(
                ledger.id, alloc.user_id, request.symbol
            )

            if position:
                # Weighted average price
                total_qty = position.quantity + alloc.quantity
                if total_qty > 0:
                    position.avg_price = (
                        (position.avg_price * position.quantity)
                        + (alloc.price * alloc.quantity)
                    ) / total_qty
                position.quantity = total_qty
                position.current_value = position.quantity * alloc.price
                position.touch()
                await self._position_repo.update(position)
            else:
                position = VirtualPositionModel(
                    ledger_id=ledger.id,
                    user_id=alloc.user_id,
                    symbol=request.symbol,
                    quantity=alloc.quantity,
                    avg_price=alloc.price,
                    current_value=alloc.quantity * alloc.price,
                    virtual_balance=0.0,
                )
                await self._position_repo.create(position)

            # Record entry
            entry = LedgerEntryModel(
                ledger_id=ledger.id,
                user_id=alloc.user_id,
                entry_type=LedgerEntryType.ALLOCATION,
                symbol=request.symbol,
                quantity=alloc.quantity,
                price=alloc.price,
                amount=alloc.quantity * alloc.price,
                description=f"Allocation for order {request.order_id}" if request.order_id else "Group order allocation",
            )
            await self._entry_repo.create(entry)

        ledger.touch()
        await self._ledger_repo.update(ledger)

        logger.info(
            "allocation_recorded",
            group_id=str(group_id),
            symbol=request.symbol,
            members=len(request.allocations),
        )
        return LedgerResponse.model_validate(ledger)

    # =========================================================================
    # TRANSFER
    # =========================================================================

    async def transfer_ownership(
        self, group_id: UUID, request: TransferOwnershipRequest
    ) -> LedgerResponse:
        """Transfer virtual ownership between users in a group."""
        ledger = await self._ledger_repo.get_by_group(group_id)
        if not ledger:
            raise EntityNotFoundException("GroupLedger", str(group_id))

        # Validate sender has shares
        from_position = await self._position_repo.get_by_ledger_user_symbol(
            ledger.id, request.from_user_id, request.symbol
        )
        if not from_position or from_position.quantity < request.quantity:
            avail = from_position.quantity if from_position else 0
            raise PositionNotFoundError(
                user_id=str(request.from_user_id),
                symbol=request.symbol,
                group_id=str(group_id),
            )

        # Deduct from sender
        from_position.quantity -= request.quantity
        from_position.current_value = from_position.quantity * from_position.avg_price
        from_position.touch()
        await self._position_repo.update(from_position)

        # Credit to receiver
        to_position = await self._position_repo.get_by_ledger_user_symbol(
            ledger.id, request.to_user_id, request.symbol
        )
        if to_position:
            total_qty = to_position.quantity + request.quantity
            if total_qty > 0:
                to_position.avg_price = (
                    (to_position.avg_price * to_position.quantity)
                    + (from_position.avg_price * request.quantity)
                ) / total_qty
            to_position.quantity = total_qty
            to_position.current_value = to_position.quantity * to_position.avg_price
            to_position.touch()
            await self._position_repo.update(to_position)
        else:
            to_position = VirtualPositionModel(
                ledger_id=ledger.id,
                user_id=request.to_user_id,
                symbol=request.symbol,
                quantity=request.quantity,
                avg_price=from_position.avg_price,
                current_value=request.quantity * from_position.avg_price,
                virtual_balance=0.0,
            )
            await self._position_repo.create(to_position)

        # Record entries for both sides
        transfer_amount = request.quantity * from_position.avg_price
        await self._entry_repo.create(LedgerEntryModel(
            ledger_id=ledger.id,
            user_id=request.from_user_id,
            entry_type=LedgerEntryType.TRANSFER_OUT,
            symbol=request.symbol,
            quantity=request.quantity,
            price=from_position.avg_price,
            amount=transfer_amount,
            description=request.note or f"Transfer to {request.to_user_id}",
        ))
        await self._entry_repo.create(LedgerEntryModel(
            ledger_id=ledger.id,
            user_id=request.to_user_id,
            entry_type=LedgerEntryType.TRANSFER_IN,
            symbol=request.symbol,
            quantity=request.quantity,
            price=from_position.avg_price,
            amount=transfer_amount,
            description=request.note or f"Transfer from {request.from_user_id}",
        ))

        ledger.touch()
        await self._ledger_repo.update(ledger)

        logger.info(
            "ownership_transferred",
            group_id=str(group_id),
            symbol=request.symbol,
            quantity=request.quantity,
        )
        return LedgerResponse.model_validate(ledger)

    # =========================================================================
    # GIFT
    # =========================================================================

    async def record_gift(
        self, group_id: UUID, request: GiftRequest
    ) -> LedgerResponse:
        """Record a stock gift (Lì xì chứng khoán)."""
        ledger = await self._ledger_repo.get_by_group(group_id)
        if not ledger:
            raise EntityNotFoundException("GroupLedger", str(group_id))

        # If from_user_id set, deduct from sender
        if request.from_user_id:
            from_pos = await self._position_repo.get_by_ledger_user_symbol(
                ledger.id, request.from_user_id, request.symbol
            )
            if not from_pos or from_pos.quantity < request.quantity:
                raise PositionNotFoundError(
                    user_id=str(request.from_user_id),
                    symbol=request.symbol,
                    group_id=str(group_id),
                )
            from_pos.quantity -= request.quantity
            from_pos.current_value = from_pos.quantity * from_pos.avg_price
            from_pos.touch()
            await self._position_repo.update(from_pos)

            await self._entry_repo.create(LedgerEntryModel(
                ledger_id=ledger.id,
                user_id=request.from_user_id,
                entry_type=LedgerEntryType.GIFT_OUT,
                symbol=request.symbol,
                quantity=request.quantity,
                price=request.price,
                amount=request.quantity * request.price,
                description=request.note or f"Gift to {request.to_user_id}",
            ))

        # Credit to receiver
        to_pos = await self._position_repo.get_by_ledger_user_symbol(
            ledger.id, request.to_user_id, request.symbol
        )
        if to_pos:
            total_qty = to_pos.quantity + request.quantity
            if total_qty > 0:
                to_pos.avg_price = (
                    (to_pos.avg_price * to_pos.quantity)
                    + (request.price * request.quantity)
                ) / total_qty
            to_pos.quantity = total_qty
            to_pos.current_value = to_pos.quantity * to_pos.avg_price
            to_pos.touch()
            await self._position_repo.update(to_pos)
        else:
            to_pos = VirtualPositionModel(
                ledger_id=ledger.id,
                user_id=request.to_user_id,
                symbol=request.symbol,
                quantity=request.quantity,
                avg_price=request.price,
                current_value=request.quantity * request.price,
                virtual_balance=0.0,
            )
            await self._position_repo.create(to_pos)

        await self._entry_repo.create(LedgerEntryModel(
            ledger_id=ledger.id,
            user_id=request.to_user_id,
            entry_type=LedgerEntryType.GIFT_IN,
            symbol=request.symbol,
            quantity=request.quantity,
            price=request.price,
            amount=request.quantity * request.price,
            description=request.note or "Gift received",
        ))

        ledger.touch()
        await self._ledger_repo.update(ledger)

        logger.info(
            "gift_recorded",
            group_id=str(group_id),
            to_user=str(request.to_user_id),
            symbol=request.symbol,
        )
        return LedgerResponse.model_validate(ledger)

    # =========================================================================
    # NAV CALCULATION
    # =========================================================================

    async def calculate_user_nav(self, group_id: UUID, user_id: UUID) -> float:
        """Calculate user's NAV in a group (sum of position values + cash)."""
        ledger = await self._ledger_repo.get_by_group(group_id)
        if not ledger:
            raise EntityNotFoundException("GroupLedger", str(group_id))

        positions = await self._position_repo.get_by_ledger_and_user(ledger.id, user_id)

        total_nav = 0.0
        for pos in positions:
            if pos.symbol == "__CASH__":
                total_nav += pos.virtual_balance
            else:
                total_nav += pos.current_value

        return total_nav
