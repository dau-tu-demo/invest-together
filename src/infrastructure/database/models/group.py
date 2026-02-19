"""SQLAlchemy models for Group and GroupMember entities."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String, Boolean, Float, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.database.models.base import Base
from src.infrastructure.database.models.enums import GroupType, MemberRole


class GroupModel(Base):
    """SQLAlchemy model for groups table."""

    __tablename__ = "groups"

    # Primary key
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    # Core fields
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    group_type: Mapped[str] = mapped_column(String(50), nullable=False)
    owner_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    # JSONB for group settings
    settings: Mapped[dict | None] = mapped_column(JSONB, nullable=True, default=dict)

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
    owner: Mapped["UserModel"] = relationship(
        "UserModel",
        lazy="raise",
        foreign_keys=[owner_id],
    )
    members: Mapped[list["GroupMemberModel"]] = relationship(
        "GroupMemberModel",
        back_populates="group",
        lazy="raise",
    )
    ledger: Mapped["GroupLedgerModel | None"] = relationship(
        "GroupLedgerModel",
        back_populates="group",
        lazy="raise",
        uselist=False,
    )

    # ========== Computed Properties ==========

    @property
    def group_type_enum(self) -> GroupType:
        """Get group type as enum."""
        return GroupType(self.group_type)

    # ========== State Methods ==========

    def deactivate(self) -> None:
        """Deactivate the group."""
        self.is_active = False
        self.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

    def activate(self) -> None:
        """Activate the group."""
        self.is_active = True
        self.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

    def touch(self) -> None:
        """Update timestamp."""
        self.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)


class GroupMemberModel(Base):
    """SQLAlchemy model for group_members join table."""

    __tablename__ = "group_members"
    __table_args__ = (
        UniqueConstraint("group_id", "user_id", name="uq_group_member"),
    )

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
        index=True,
    )
    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )
    broker_account_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("broker_accounts.id"),
        nullable=True,
    )

    # Member properties
    role: Mapped[str] = mapped_column(String(50), nullable=False, default=MemberRole.MEMBER)
    allocation_percent: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    daily_limit: Mapped[float | None] = mapped_column(Float, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    # Timestamps
    joined_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )

    # Relationships
    group: Mapped["GroupModel"] = relationship(
        "GroupModel",
        back_populates="members",
        lazy="raise",
    )
    user: Mapped["UserModel"] = relationship(
        "UserModel",
        back_populates="group_memberships",
        lazy="raise",
    )
    broker_account: Mapped["BrokerAccountModel | None"] = relationship(
        "BrokerAccountModel",
        lazy="raise",
    )

    # ========== Computed Properties ==========

    @property
    def role_enum(self) -> MemberRole:
        """Get role as enum."""
        return MemberRole(self.role)


# Avoid circular imports
from src.infrastructure.database.models.user import UserModel  # noqa: E402
from src.infrastructure.database.models.broker import BrokerAccountModel  # noqa: E402
from src.infrastructure.database.models.ledger import GroupLedgerModel  # noqa: E402
