"""SQLAlchemy model for User entity."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.database.models.base import Base
from src.infrastructure.database.models.enums import AccountStatus, UserRole


class UserModel(Base):
    """SQLAlchemy model for users table."""

    __tablename__ = "users"

    # Primary key
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    # Core fields
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(50), nullable=False, default=UserRole.ADULT)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    date_of_birth: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    parent_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=True,
        index=True,
    )

    # Profile
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    bio: Mapped[str | None] = mapped_column(String(1000), nullable=True)

    # Status & auth
    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default=AccountStatus.PENDING_VERIFICATION,
    )
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    email_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    phone_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    # JSONB for embedded objects
    settings: Mapped[dict | None] = mapped_column(JSONB, nullable=True, default=dict)
    investment_profile: Mapped[dict | None] = mapped_column(JSONB, nullable=True, default=dict)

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
    children: Mapped[list["UserModel"]] = relationship(
        "UserModel",
        back_populates="parent",
        lazy="raise",
    )
    parent: Mapped["UserModel | None"] = relationship(
        "UserModel",
        back_populates="children",
        remote_side=[id],
        lazy="raise",
    )
    broker_accounts: Mapped[list["BrokerAccountModel"]] = relationship(
        "BrokerAccountModel",
        back_populates="user",
        lazy="raise",
    )
    group_memberships: Mapped[list["GroupMemberModel"]] = relationship(
        "GroupMemberModel",
        back_populates="user",
        lazy="raise",
    )

    # ========== Computed Properties ==========

    @property
    def role_enum(self) -> UserRole:
        """Get role as enum."""
        return UserRole(self.role)

    @property
    def status_enum(self) -> AccountStatus:
        """Get status as enum."""
        return AccountStatus(self.status)

    @property
    def is_child(self) -> bool:
        """Check if user is a child or teen."""
        return self.role in [UserRole.CHILD, UserRole.TEEN]

    @property
    def is_parent(self) -> bool:
        """Check if user is a parent."""
        return self.role == UserRole.PARENT

    # ========== Status Transition Methods ==========

    def activate(self) -> None:
        """Activate user account."""
        self.status = AccountStatus.ACTIVE
        self.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

    def deactivate(self) -> None:
        """Deactivate user account."""
        self.status = AccountStatus.INACTIVE
        self.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

    def suspend(self) -> None:
        """Suspend user account."""
        self.status = AccountStatus.SUSPENDED
        self.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

    def verify_email(self) -> None:
        """Mark email as verified."""
        self.email_verified = True
        self.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

    def verify_phone(self) -> None:
        """Mark phone as verified."""
        self.phone_verified = True
        self.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

    def record_login(self) -> None:
        """Record login timestamp."""
        self.last_login_at = datetime.now(timezone.utc).replace(tzinfo=None)
        self.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

    def touch(self) -> None:
        """Update the updated_at timestamp."""
        self.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)


# Avoid circular imports
from src.infrastructure.database.models.broker import BrokerAccountModel  # noqa: E402
from src.infrastructure.database.models.group import GroupMemberModel  # noqa: E402
