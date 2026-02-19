"""Concrete service protocol definitions for SmartVest."""

from typing import Protocol, runtime_checkable
from uuid import UUID

from src.application.dto.user_dto import (
    CreateUserRequest,
    UpdateProfileRequest,
    UpdateSettingsRequest,
    UpdateInvestmentProfileRequest,
    CreateChildRequest,
    UserResponse,
    UserDetailResponse,
)
from src.application.dto.group_dto import (
    CreateGroupRequest,
    AddMemberRequest,
    UpdateGroupSettingsRequest,
    SetDailyLimitRequest,
    GroupResponse,
    GroupDetailResponse,
    GroupMemberResponse,
)
from src.application.dto.broker_dto import (
    ConnectBrokerRequest,
    PlaceOrderRequest,
    BrokerAccountResponse,
    PortfolioResponse,
    QuoteResponse,
    OrderResponse,
)
from src.application.dto.ledger_dto import (
    AddBalanceRequest,
    RecordAllocationRequest,
    TransferOwnershipRequest,
    GiftRequest,
    LedgerResponse,
    PositionResponse,
)


# ============================================================================
# USER SERVICE
# ============================================================================


@runtime_checkable
class UserServiceProtocol(Protocol):
    """Protocol for User service."""

    async def create_user(self, request: CreateUserRequest) -> UserResponse:
        """Create a new user."""
        ...

    async def get_user(self, user_id: UUID) -> UserDetailResponse:
        """Get user by ID."""
        ...

    async def get_user_by_email(self, email: str) -> UserDetailResponse:
        """Get user by email."""
        ...

    async def update_profile(self, user_id: UUID, request: UpdateProfileRequest) -> UserResponse:
        """Update user profile."""
        ...

    async def update_settings(self, user_id: UUID, request: UpdateSettingsRequest) -> UserResponse:
        """Update user settings."""
        ...

    async def update_investment_profile(
        self, user_id: UUID, request: UpdateInvestmentProfileRequest
    ) -> UserResponse:
        """Update user investment profile."""
        ...

    async def activate_user(self, user_id: UUID) -> UserResponse:
        """Activate user account."""
        ...

    async def get_children(self, parent_id: UUID) -> list[UserResponse]:
        """Get children of a parent user."""
        ...

    async def create_child_account(
        self, parent_id: UUID, request: CreateChildRequest
    ) -> UserResponse:
        """Create a child account under a parent."""
        ...


# ============================================================================
# GROUP SERVICE
# ============================================================================


@runtime_checkable
class GroupServiceProtocol(Protocol):
    """Protocol for Group service."""

    async def create_group(self, request: CreateGroupRequest) -> GroupResponse:
        """Create a new group."""
        ...

    async def get_group(self, group_id: UUID) -> GroupDetailResponse:
        """Get group by ID."""
        ...

    async def get_user_groups(self, user_id: UUID) -> list[GroupResponse]:
        """Get groups for a user."""
        ...

    async def add_member(self, group_id: UUID, request: AddMemberRequest) -> GroupMemberResponse:
        """Add a member to a group."""
        ...

    async def remove_member(self, group_id: UUID, user_id: UUID) -> bool:
        """Remove a member from a group."""
        ...

    async def update_settings(
        self, group_id: UUID, request: UpdateGroupSettingsRequest
    ) -> GroupResponse:
        """Update group settings."""
        ...

    async def get_group_members(self, group_id: UUID) -> list[GroupMemberResponse]:
        """Get members of a group."""
        ...

    async def link_broker_account(
        self, group_id: UUID, user_id: UUID, broker_account_id: UUID
    ) -> GroupMemberResponse:
        """Link a broker account to a group member."""
        ...

    async def set_child_daily_limit(
        self, group_id: UUID, child_id: UUID, request: SetDailyLimitRequest
    ) -> GroupMemberResponse:
        """Set daily limit for a child member."""
        ...


# ============================================================================
# BROKER SERVICE
# ============================================================================


@runtime_checkable
class BrokerServiceProtocol(Protocol):
    """Protocol for Broker service."""

    async def connect_broker(
        self, user_id: UUID, request: ConnectBrokerRequest
    ) -> BrokerAccountResponse:
        """Connect a broker account."""
        ...

    async def disconnect_broker(self, account_id: UUID) -> BrokerAccountResponse:
        """Disconnect a broker account."""
        ...

    async def sync_account(self, account_id: UUID) -> BrokerAccountResponse:
        """Sync broker account data."""
        ...

    async def get_user_accounts(self, user_id: UUID) -> list[BrokerAccountResponse]:
        """Get broker accounts for a user."""
        ...

    async def get_buying_power(self, account_id: UUID) -> float:
        """Get buying power for a broker account."""
        ...

    async def get_portfolio(self, account_id: UUID) -> PortfolioResponse:
        """Get portfolio for a broker account."""
        ...

    async def get_quote(self, symbol: str) -> QuoteResponse:
        """Get a stock quote."""
        ...

    async def get_quotes(self, symbols: list[str]) -> list[QuoteResponse]:
        """Get multiple stock quotes."""
        ...

    async def place_order(self, account_id: UUID, request: PlaceOrderRequest) -> OrderResponse:
        """Place an order."""
        ...


# ============================================================================
# LEDGER SERVICE
# ============================================================================


@runtime_checkable
class LedgerServiceProtocol(Protocol):
    """Protocol for Ledger service."""

    async def create_ledger(
        self, group_id: UUID, owner_broker_account_id: UUID
    ) -> LedgerResponse:
        """Create a ledger for a group."""
        ...

    async def get_ledger(self, group_id: UUID) -> LedgerResponse:
        """Get ledger for a group."""
        ...

    async def get_user_positions(
        self, group_id: UUID, user_id: UUID
    ) -> list[PositionResponse]:
        """Get user positions in a group ledger."""
        ...

    async def get_virtual_balance(self, group_id: UUID, user_id: UUID) -> float:
        """Get user's virtual balance in a group."""
        ...

    async def add_virtual_balance(
        self, group_id: UUID, request: AddBalanceRequest
    ) -> float:
        """Add virtual balance for a user."""
        ...

    async def record_allocation(
        self, group_id: UUID, request: RecordAllocationRequest
    ) -> LedgerResponse:
        """Record an order allocation."""
        ...

    async def transfer_ownership(
        self, group_id: UUID, request: TransferOwnershipRequest
    ) -> LedgerResponse:
        """Transfer virtual ownership between users."""
        ...

    async def record_gift(
        self, group_id: UUID, request: GiftRequest
    ) -> LedgerResponse:
        """Record a gift between users."""
        ...

    async def calculate_user_nav(self, group_id: UUID, user_id: UUID) -> float:
        """Calculate user's NAV in a group."""
        ...
