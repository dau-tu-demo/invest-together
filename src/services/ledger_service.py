"""
Virtual Ledger Service.
Manages virtual ownership tracking within groups.
"""

from typing import Optional, List, Dict
from datetime import datetime

from src.core.base import Result
from src.core.exceptions import (
    LedgerException,
    InsufficientVirtualBalanceError,
    PositionNotFoundError,
)
from src.domain.ledger import (
    GroupLedger,
    VirtualPosition,
    LedgerAllocation,
    LedgerEntryType,
)
from src.domain.group import Group
from src.infrastructure.repositories import (
    InMemoryVirtualLedgerRepository,
    InMemoryGroupRepository,
)


class VirtualLedgerService:
    """
    Service for managing virtual ownership ledger.
    Follows Single Responsibility Principle.
    """

    def __init__(
        self,
        ledger_repository: InMemoryVirtualLedgerRepository,
        group_repository: InMemoryGroupRepository,
    ):
        self._ledger_repo = ledger_repository
        self._group_repo = group_repository

    async def create_ledger_for_group(
        self, group_id: str, owner_broker_account_id: str
    ) -> Result[GroupLedger]:
        """Create a new virtual ledger for a group"""
        # Check if group exists
        group = await self._group_repo.get_by_id(group_id)
        if not group:
            return Result.fail("Group not found")

        # Check if ledger already exists
        existing = await self._ledger_repo.get_by_group_id(group_id)
        if existing:
            return Result.fail("Ledger already exists for this group")

        # Create ledger
        ledger = GroupLedger(
            group_id=group_id, owner_broker_account_id=owner_broker_account_id
        )

        # Initialize virtual balances for all members
        for member in group.active_members:
            ledger.set_virtual_balance(member.user_id, 0.0)

        await self._ledger_repo.save(ledger)

        # Link ledger to group
        group.set_ledger_id(ledger.id)
        await self._group_repo.save(group)

        return Result.ok(ledger)

    async def get_ledger(self, group_id: str) -> Result[GroupLedger]:
        """Get ledger for a group"""
        ledger = await self._ledger_repo.get_by_group_id(group_id)
        if not ledger:
            return Result.fail("Ledger not found")
        return Result.ok(ledger)

    async def get_user_positions(
        self, user_id: str, group_id: str
    ) -> Result[List[VirtualPosition]]:
        """Get user's virtual positions in a group"""
        ledger = await self._ledger_repo.get_by_group_id(group_id)
        if not ledger:
            return Result.fail("Ledger not found")

        positions = ledger.get_user_positions(user_id)
        return Result.ok(positions)

    async def get_virtual_balance(self, user_id: str, group_id: str) -> Result[float]:
        """Get user's virtual cash balance in a group"""
        ledger = await self._ledger_repo.get_by_group_id(group_id)
        if not ledger:
            return Result.fail("Ledger not found")

        balance = ledger.get_virtual_balance(user_id)
        return Result.ok(balance)

    async def add_virtual_balance(
        self, user_id: str, group_id: str, amount: float, note: Optional[str] = None
    ) -> Result[float]:
        """Add to user's virtual cash balance (e.g., parent funding child)"""
        ledger = await self._ledger_repo.get_by_group_id(group_id)
        if not ledger:
            return Result.fail("Ledger not found")

        ledger.add_to_virtual_balance(user_id, amount)
        await self._ledger_repo.save(ledger)

        new_balance = ledger.get_virtual_balance(user_id)
        return Result.ok(new_balance)

    async def record_order_allocation(
        self,
        group_id: str,
        symbol: str,
        allocations: List[LedgerAllocation],
        order_id: Optional[str] = None,
    ) -> Result[GroupLedger]:
        """
        Record allocation of shares after a group order is executed.
        This is called after the actual broker order is filled.
        """
        ledger = await self._ledger_repo.get_by_group_id(group_id)
        if not ledger:
            return Result.fail("Ledger not found")

        # Validate allocations
        for alloc in allocations:
            if alloc.quantity <= 0:
                return Result.fail(f"Invalid quantity for user {alloc.user_id}")

        # Record the allocations
        ledger.record_allocation(
            allocations=allocations, symbol=symbol, reference_order_id=order_id
        )

        await self._ledger_repo.save(ledger)
        return Result.ok(ledger)

    async def transfer_ownership(
        self,
        group_id: str,
        from_user_id: str,
        to_user_id: str,
        symbol: str,
        quantity: int,
        note: Optional[str] = None,
    ) -> Result[bool]:
        """Transfer virtual ownership between users in a group"""
        ledger = await self._ledger_repo.get_by_group_id(group_id)
        if not ledger:
            return Result.fail("Ledger not found")

        # Check if sender has sufficient shares
        position = ledger.get_position(from_user_id, symbol)
        if not position or position.quantity < quantity:
            return Result.fail(
                f"Insufficient shares. User has {position.quantity if position else 0} "
                f"but trying to transfer {quantity}"
            )

        # Perform transfer
        success = ledger.transfer_ownership(
            from_user_id=from_user_id,
            to_user_id=to_user_id,
            symbol=symbol,
            quantity=quantity,
            note=note,
        )

        if not success:
            return Result.fail("Transfer failed")

        await self._ledger_repo.save(ledger)
        return Result.ok(True)

    async def record_gift(
        self,
        group_id: str,
        to_user_id: str,
        symbol: str,
        quantity: int,
        price: float,
        from_user_id: Optional[str] = None,
        note: Optional[str] = None,
    ) -> Result[bool]:
        """
        Record a stock gift (Lì xì chứng khoán).
        If from_user_id is provided, it's an internal transfer.
        Otherwise, it's an external gift (e.g., from QR code).
        """
        ledger = await self._ledger_repo.get_by_group_id(group_id)
        if not ledger:
            return Result.fail("Ledger not found")

        ledger.record_gift(
            to_user_id=to_user_id,
            symbol=symbol,
            quantity=quantity,
            price=price,
            from_user_id=from_user_id,
            note=note,
        )

        await self._ledger_repo.save(ledger)
        return Result.ok(True)

    async def get_group_summary(self, group_id: str) -> Result[Dict]:
        """Get summary of group's virtual ledger"""
        ledger = await self._ledger_repo.get_by_group_id(group_id)
        if not ledger:
            return Result.fail("Ledger not found")

        return Result.ok(ledger.get_summary())

    async def calculate_user_nav(
        self, user_id: str, group_id: str, current_prices: Dict[str, float]
    ) -> Result[Dict]:
        """
        Calculate Net Asset Value for a user in a group.
        Requires current prices for all held symbols.
        """
        ledger = await self._ledger_repo.get_by_group_id(group_id)
        if not ledger:
            return Result.fail("Ledger not found")

        positions = ledger.get_user_positions(user_id)
        cash_balance = ledger.get_virtual_balance(user_id)

        total_cost = 0.0
        total_market_value = 0.0
        position_details = []

        for pos in positions:
            price = current_prices.get(pos.symbol, pos.avg_cost)
            market_value = pos.quantity * price
            cost = pos.quantity * pos.avg_cost
            pnl = market_value - cost
            pnl_percent = (pnl / cost * 100) if cost > 0 else 0

            total_cost += cost
            total_market_value += market_value

            position_details.append(
                {
                    "symbol": pos.symbol,
                    "quantity": pos.quantity,
                    "avg_cost": pos.avg_cost,
                    "current_price": price,
                    "market_value": market_value,
                    "unrealized_pnl": pnl,
                    "unrealized_pnl_percent": round(pnl_percent, 2),
                }
            )

        total_nav = total_market_value + cash_balance
        total_pnl = total_market_value - total_cost
        total_pnl_percent = (total_pnl / total_cost * 100) if total_cost > 0 else 0

        return Result.ok(
            {
                "user_id": user_id,
                "group_id": group_id,
                "cash_balance": cash_balance,
                "positions": position_details,
                "total_market_value": total_market_value,
                "total_cost": total_cost,
                "total_unrealized_pnl": total_pnl,
                "total_unrealized_pnl_percent": round(total_pnl_percent, 2),
                "total_nav": total_nav,
            }
        )
