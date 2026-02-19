"""SQLAlchemy model for BrokerAccount entity."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String, Float, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.database.models.base import Base
from src.infrastructure.database.models.enums import BrokerConnectionStatus, BrokerType


class BrokerAccountModel(Base):
    """SQLAlchemy model for broker_accounts table."""

    __tablename__ = "broker_accounts"

    # Primary key
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    # Foreign key
    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    # Broker details
    broker_type: Mapped[str] = mapped_column(String(50), nullable=False)
    broker_account_id: Mapped[str] = mapped_column(String(100), nullable=False)
    account_name: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Connection status
    connection_status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default=BrokerConnectionStatus.DISCONNECTED,
    )

    # Auth (encrypted in production)
    auth_token_encrypted: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    token_expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)

    # Account data
    last_sync_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    buying_power: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    portfolio: Mapped[dict | None] = mapped_column(JSONB, nullable=True, default=list)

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
    user: Mapped["UserModel"] = relationship(
        "UserModel",
        back_populates="broker_accounts",
        lazy="raise",
    )

    # ========== Computed Properties ==========

    @property
    def broker_type_enum(self) -> BrokerType:
        """Get broker type as enum."""
        return BrokerType(self.broker_type)

    @property
    def connection_status_enum(self) -> BrokerConnectionStatus:
        """Get connection status as enum."""
        return BrokerConnectionStatus(self.connection_status)

    @property
    def is_connected(self) -> bool:
        """Check if broker is connected."""
        return self.connection_status == BrokerConnectionStatus.CONNECTED

    # ========== State Methods ==========

    def mark_connected(self, auth_token: str, expires_at: datetime | None = None) -> None:
        """Mark broker as connected with auth token."""
        self.connection_status = BrokerConnectionStatus.CONNECTED
        self.auth_token_encrypted = auth_token
        self.token_expires_at = expires_at
        self.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

    def mark_disconnected(self) -> None:
        """Mark broker as disconnected."""
        self.connection_status = BrokerConnectionStatus.DISCONNECTED
        self.auth_token_encrypted = None
        self.token_expires_at = None
        self.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

    def mark_expired(self) -> None:
        """Mark broker token as expired."""
        self.connection_status = BrokerConnectionStatus.EXPIRED
        self.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

    def mark_error(self) -> None:
        """Mark broker as having an error."""
        self.connection_status = BrokerConnectionStatus.ERROR
        self.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

    def update_sync(self, buying_power: float, portfolio: list[dict]) -> None:
        """Update account data after sync."""
        self.buying_power = buying_power
        self.portfolio = portfolio
        self.last_sync_at = datetime.now(timezone.utc).replace(tzinfo=None)
        self.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

    def touch(self) -> None:
        """Update timestamp."""
        self.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)


# Avoid circular imports
from src.infrastructure.database.models.user import UserModel  # noqa: E402
