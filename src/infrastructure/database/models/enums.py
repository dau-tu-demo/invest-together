"""Status and type enums for SmartVest models.

These enums are used as column types in SQLAlchemy models
and mirrored in DTOs for API serialization.
"""

from enum import StrEnum


# ============================================================================
# USER ENUMS
# ============================================================================


class UserRole(StrEnum):
    """User roles in the system."""

    ADULT = "adult"
    PARENT = "parent"
    CHILD = "child"
    TEEN = "teen"
    ADMIN = "admin"


class AccountStatus(StrEnum):
    """User account status."""

    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING_VERIFICATION = "pending_verification"


class RiskTolerance(StrEnum):
    """Risk tolerance level for investment profile."""

    CONSERVATIVE = "conservative"
    MODERATE = "moderate"
    AGGRESSIVE = "aggressive"


# ============================================================================
# GROUP ENUMS
# ============================================================================


class GroupType(StrEnum):
    """Type of investment group."""

    FRIENDS = "friends"
    COUPLE = "couple"
    FAMILY = "family"
    COMMUNITY = "community"


class VotingMechanism(StrEnum):
    """Voting mechanism for group decisions."""

    UNANIMOUS = "unanimous"
    MAJORITY = "majority"
    FOLLOW_LEADER = "follow_leader"


class MemberRole(StrEnum):
    """Role of a member within a group."""

    OWNER = "owner"
    LEADER = "leader"
    MEMBER = "member"
    FOLLOWER = "follower"
    CHILD = "child"


class AllocationMethod(StrEnum):
    """How to split orders among members."""

    EQUAL_AMOUNT = "equal_amount"
    EQUAL_PERCENT = "equal_percent"
    CUSTOM = "custom"


# ============================================================================
# BROKER ENUMS
# ============================================================================


class BrokerType(StrEnum):
    """Supported broker types."""

    TCBS = "tcbs"
    SSI = "ssi"
    VNDIRECT = "vndirect"
    MOCK = "mock"


class BrokerConnectionStatus(StrEnum):
    """Broker account connection status."""

    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    EXPIRED = "expired"
    ERROR = "error"


class OrderSide(StrEnum):
    """Order side."""

    BUY = "buy"
    SELL = "sell"


class OrderType(StrEnum):
    """Order type."""

    MARKET = "market"
    LIMIT = "limit"
    ATO = "ato"
    ATC = "atc"


class OrderStatus(StrEnum):
    """Order execution status."""

    PENDING = "pending"
    SUBMITTED = "submitted"
    FILLED = "filled"
    PARTIALLY_FILLED = "partially_filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"
    FAILED = "failed"


# ============================================================================
# LEDGER ENUMS
# ============================================================================


class LedgerEntryType(StrEnum):
    """Type of ledger entry."""

    ALLOCATION = "allocation"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT = "transfer_out"
    GIFT_IN = "gift_in"
    GIFT_OUT = "gift_out"
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    ADJUSTMENT = "adjustment"
