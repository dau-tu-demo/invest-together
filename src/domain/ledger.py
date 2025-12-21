"""
Domain Models - Virtual Ledger for tracking ownership within groups
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List, Dict
from enum import Enum
from uuid import uuid4

from src.core.base import Entity, AggregateRoot


class LedgerEntryType(str, Enum):
    """Type of ledger entry"""

    ALLOCATION = "ALLOCATION"  # Initial allocation after order
    TRANSFER = "TRANSFER"  # Transfer between users
    ADJUSTMENT = "ADJUSTMENT"  # Manual adjustment
    GIFT = "GIFT"  # Gift (e.g., Lì xì)


@dataclass
class VirtualPosition:
    """
    Virtual ownership position within a group.
    Tracks how much of the actual broker position belongs to each user.
    """

    user_id: str
    symbol: str
    quantity: int
    avg_cost: float
    allocated_at: datetime

    @property
    def total_cost(self) -> float:
        return self.quantity * self.avg_cost

    def to_dict(self) -> dict:
        return {
            "user_id": self.user_id,
            "symbol": self.symbol,
            "quantity": self.quantity,
            "avg_cost": self.avg_cost,
            "total_cost": self.total_cost,
            "allocated_at": self.allocated_at.isoformat(),
        }


@dataclass
class LedgerEntry:
    """
    A single entry in the virtual ledger.
    Records all changes to virtual ownership.
    """

    id: str
    entry_type: LedgerEntryType
    user_id: str
    symbol: str
    quantity: int  # Positive for credit, negative for debit
    price: float
    reference_order_id: Optional[str]  # Link to actual broker order
    note: Optional[str]
    created_at: datetime

    @classmethod
    def create(
        cls,
        entry_type: LedgerEntryType,
        user_id: str,
        symbol: str,
        quantity: int,
        price: float,
        reference_order_id: Optional[str] = None,
        note: Optional[str] = None,
    ) -> "LedgerEntry":
        return cls(
            id=str(uuid4()),
            entry_type=entry_type,
            user_id=user_id,
            symbol=symbol,
            quantity=quantity,
            price=price,
            reference_order_id=reference_order_id,
            note=note,
            created_at=datetime.utcnow(),
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "entry_type": self.entry_type.value,
            "user_id": self.user_id,
            "symbol": self.symbol,
            "quantity": self.quantity,
            "price": self.price,
            "reference_order_id": self.reference_order_id,
            "note": self.note,
            "created_at": self.created_at.isoformat(),
        }


@dataclass
class LedgerAllocation:
    """
    Allocation instruction for distributing shares after order execution.
    Used in group orders to specify how shares are split.
    """

    user_id: str
    quantity: int
    price: float

    def to_dict(self) -> dict:
        return {"user_id": self.user_id, "quantity": self.quantity, "price": self.price}


class GroupLedger(AggregateRoot):
    """
    Virtual Ledger aggregate root.
    Tracks virtual ownership of securities within a group.

    Example: In father's broker account there are 1000 HPG shares,
    but the ledger records: Father 500, Mother 300, Child 200
    """

    def __init__(
        self,
        group_id: str,
        owner_broker_account_id: str,  # The actual broker account holding the securities
        id: Optional[str] = None,
    ):
        super().__init__(id)
        self._group_id = group_id
        self._owner_broker_account_id = owner_broker_account_id
        self._positions: Dict[str, Dict[str, VirtualPosition]] = (
            {}
        )  # user_id -> symbol -> position
        self._entries: List[LedgerEntry] = []
        self._virtual_balances: Dict[str, float] = {}  # user_id -> cash balance

    @property
    def group_id(self) -> str:
        return self._group_id

    @property
    def owner_broker_account_id(self) -> str:
        return self._owner_broker_account_id

    @property
    def entries(self) -> List[LedgerEntry]:
        return self._entries.copy()

    def get_user_positions(self, user_id: str) -> List[VirtualPosition]:
        """Get all positions for a user"""
        if user_id not in self._positions:
            return []
        return list(self._positions[user_id].values())

    def get_position(self, user_id: str, symbol: str) -> Optional[VirtualPosition]:
        """Get specific position for a user and symbol"""
        if user_id not in self._positions:
            return None
        return self._positions[user_id].get(symbol)

    def get_virtual_balance(self, user_id: str) -> float:
        """Get virtual cash balance for a user"""
        return self._virtual_balances.get(user_id, 0.0)

    def set_virtual_balance(self, user_id: str, amount: float) -> None:
        """Set virtual cash balance for a user"""
        self._virtual_balances[user_id] = amount
        self.touch()

    def add_to_virtual_balance(self, user_id: str, amount: float) -> None:
        """Add to virtual cash balance"""
        current = self._virtual_balances.get(user_id, 0.0)
        self._virtual_balances[user_id] = current + amount
        self.touch()

    def get_all_positions_for_symbol(self, symbol: str) -> List[VirtualPosition]:
        """Get all positions for a symbol across all users"""
        positions = []
        for user_positions in self._positions.values():
            if symbol in user_positions:
                positions.append(user_positions[symbol])
        return positions

    def get_total_quantity_for_symbol(self, symbol: str) -> int:
        """Get total quantity of a symbol across all users"""
        return sum(p.quantity for p in self.get_all_positions_for_symbol(symbol))

    def record_allocation(
        self,
        allocations: List[LedgerAllocation],
        symbol: str,
        reference_order_id: Optional[str] = None,
    ) -> None:
        """
        Record allocation of shares after order execution.
        This is called after a group order is filled.
        """
        for allocation in allocations:
            # Create ledger entry
            entry = LedgerEntry.create(
                entry_type=LedgerEntryType.ALLOCATION,
                user_id=allocation.user_id,
                symbol=symbol,
                quantity=allocation.quantity,
                price=allocation.price,
                reference_order_id=reference_order_id,
            )
            self._entries.append(entry)

            # Update position
            self._update_position(
                user_id=allocation.user_id,
                symbol=symbol,
                quantity_delta=allocation.quantity,
                price=allocation.price,
            )

        self.touch()

    def transfer_ownership(
        self,
        from_user_id: str,
        to_user_id: str,
        symbol: str,
        quantity: int,
        note: Optional[str] = None,
    ) -> bool:
        """
        Transfer virtual ownership between users.
        Returns True if successful, False if insufficient shares.
        """
        from_position = self.get_position(from_user_id, symbol)
        if not from_position or from_position.quantity < quantity:
            return False

        price = from_position.avg_cost

        # Debit from sender
        debit_entry = LedgerEntry.create(
            entry_type=LedgerEntryType.TRANSFER,
            user_id=from_user_id,
            symbol=symbol,
            quantity=-quantity,
            price=price,
            note=(
                f"Transfer to {to_user_id}: {note}"
                if note
                else f"Transfer to {to_user_id}"
            ),
        )
        self._entries.append(debit_entry)

        # Credit to receiver
        credit_entry = LedgerEntry.create(
            entry_type=LedgerEntryType.TRANSFER,
            user_id=to_user_id,
            symbol=symbol,
            quantity=quantity,
            price=price,
            note=(
                f"Transfer from {from_user_id}: {note}"
                if note
                else f"Transfer from {from_user_id}"
            ),
        )
        self._entries.append(credit_entry)

        # Update positions
        self._update_position(from_user_id, symbol, -quantity, price)
        self._update_position(to_user_id, symbol, quantity, price)

        self.touch()
        return True

    def record_gift(
        self,
        to_user_id: str,
        symbol: str,
        quantity: int,
        price: float,
        from_user_id: Optional[str] = None,
        note: Optional[str] = None,
    ) -> None:
        """
        Record a gift (e.g., Lì xì chứng khoán).
        If from_user_id is provided, it's a transfer. Otherwise, it's an external gift.
        """
        if from_user_id:
            # Internal transfer as gift
            self.transfer_ownership(
                from_user_id, to_user_id, symbol, quantity, note or "Gift"
            )
        else:
            # External gift - create new allocation
            entry = LedgerEntry.create(
                entry_type=LedgerEntryType.GIFT,
                user_id=to_user_id,
                symbol=symbol,
                quantity=quantity,
                price=price,
                note=note or "External gift",
            )
            self._entries.append(entry)
            self._update_position(to_user_id, symbol, quantity, price)

        self.touch()

    def _update_position(
        self, user_id: str, symbol: str, quantity_delta: int, price: float
    ) -> None:
        """
        Internal method to update a position.
        Handles weighted average cost calculation.
        """
        if user_id not in self._positions:
            self._positions[user_id] = {}

        if symbol not in self._positions[user_id]:
            # New position
            if quantity_delta > 0:
                self._positions[user_id][symbol] = VirtualPosition(
                    user_id=user_id,
                    symbol=symbol,
                    quantity=quantity_delta,
                    avg_cost=price,
                    allocated_at=datetime.utcnow(),
                )
        else:
            # Existing position
            position = self._positions[user_id][symbol]
            new_quantity = position.quantity + quantity_delta

            if new_quantity <= 0:
                # Position closed
                del self._positions[user_id][symbol]
            else:
                # Calculate new weighted average cost
                if quantity_delta > 0:
                    # Buying more - recalculate average
                    total_cost = (position.quantity * position.avg_cost) + (
                        quantity_delta * price
                    )
                    new_avg_cost = total_cost / new_quantity
                else:
                    # Selling - keep same average cost
                    new_avg_cost = position.avg_cost

                self._positions[user_id][symbol] = VirtualPosition(
                    user_id=user_id,
                    symbol=symbol,
                    quantity=new_quantity,
                    avg_cost=new_avg_cost,
                    allocated_at=position.allocated_at,
                )

    def get_summary(self) -> Dict:
        """Get summary of the ledger"""
        all_positions = []
        for user_id, user_positions in self._positions.items():
            for position in user_positions.values():
                all_positions.append(position.to_dict())

        return {
            "id": self.id,
            "group_id": self._group_id,
            "owner_broker_account_id": self._owner_broker_account_id,
            "positions": all_positions,
            "virtual_balances": self._virtual_balances.copy(),
            "entry_count": len(self._entries),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    def to_dict(self) -> dict:
        return {**self.get_summary(), "entries": [e.to_dict() for e in self._entries]}
