"""SQLAlchemy models for Ledger entities."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String, Float, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.database.models.base import Base
from src.infrastructure.database.models.enums import LedgerEntryType


class GroupLedgerModel(Base):
    """SQLAlchemy model for group_ledgers table.

    Tracks virtual ownership within a group's pooled investments.
    """

    __tablename__ = "group_ledgers"

    # Primary key
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    # Foreign keys
    group_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("groups.id"),
        nullable=False,
        unique=True,
        index=True,
    )
    owner_broker_account_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("broker_accounts.id"),
        nullable=False,
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )

    # Relationships
    group: Mapped["GroupModel"] = relationship(
        "GroupModel",
        back_populates="ledger",
        lazy="raise",
    )
    owner_broker_account: Mapped["BrokerAccountModel"] = relationship(
        "BrokerAccountModel",
        lazy="raise",
    )
    positions: Mapped[list["VirtualPositionModel"]] = relationship(
        "VirtualPositionModel",
        back_populates="ledger",
        lazy="raise",
    )
    entries: Mapped[list["LedgerEntryModel"]] = relationship(
        "LedgerEntryModel",
        back_populates="ledger",
        lazy="raise",
        order_by="LedgerEntryModel.created_at",
    )

    def touch(self) -> None:
        """Update timestamp."""
        self.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)


class VirtualPositionModel(Base):
    """SQLAlchemy model for virtual_positions table.

    Tracks fractional ownership of positions per user within a ledger.
    """

    __tablename__ = "virtual_positions"

    # Primary key
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    # Foreign keys
    ledger_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("group_ledgers.id"),
        nullable=False,
        index=True,
    )
    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    # Position data
    symbol: Mapped[str] = mapped_column(String(20), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    avg_price: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    current_value: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    virtual_balance: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )

    # Relationships
    ledger: Mapped["GroupLedgerModel"] = relationship(
        "GroupLedgerModel",
        back_populates="positions",
        lazy="raise",
    )

    def touch(self) -> None:
        """Update timestamp."""
        self.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)


class LedgerEntryModel(Base):
    """SQLAlchemy model for ledger_entries table.

    Immutable audit trail of all ledger operations.
    """

    __tablename__ = "ledger_entries"

    # Primary key
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    # Foreign keys
    ledger_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("group_ledgers.id"),
        nullable=False,
        index=True,
    )
    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    # Entry data
    entry_type: Mapped[str] = mapped_column(String(50), nullable=False)
    symbol: Mapped[str | None] = mapped_column(String(20), nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    price: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    amount: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Timestamp (immutable - no updated_at)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )

    # Relationships
    ledger: Mapped["GroupLedgerModel"] = relationship(
        "GroupLedgerModel",
        back_populates="entries",
        lazy="raise",
    )

    @property
    def entry_type_enum(self) -> LedgerEntryType:
        """Get entry type as enum."""
        return LedgerEntryType(self.entry_type)


# Avoid circular imports
from src.infrastructure.database.models.group import GroupModel  # noqa: E402
from src.infrastructure.database.models.broker import BrokerAccountModel  # noqa: E402
