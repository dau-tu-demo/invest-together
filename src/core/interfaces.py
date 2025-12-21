"""
Interfaces/Protocols for the SmartVest platform.
Following Interface Segregation Principle (ISP) - SOLID
"""

from abc import ABC, abstractmethod
from typing import Protocol, Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


# ============================================================================
# ENUMS & VALUE OBJECTS
# ============================================================================


class BrokerType(str, Enum):
    """Supported broker types"""

    TCBS = "TCBS"
    SSI = "SSI"
    VNDIRECT = "VNDIRECT"
    MOCK = "MOCK"  # For testing


class OrderSide(str, Enum):
    """Order side"""

    BUY = "BUY"
    SELL = "SELL"


class OrderStatus(str, Enum):
    """Order execution status"""

    PENDING = "PENDING"
    SUBMITTED = "SUBMITTED"
    FILLED = "FILLED"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"
    FAILED = "FAILED"


class OrderType(str, Enum):
    """Order type"""

    MARKET = "MARKET"
    LIMIT = "LIMIT"
    ATO = "ATO"  # At The Open
    ATC = "ATC"  # At The Close


# ============================================================================
# BROKER INTEGRATION INTERFACES (Single Responsibility Principle)
# ============================================================================


class IBrokerAuthenticator(Protocol):
    """
    Interface for broker authentication.
    Responsibility: Handle OAuth2 authentication with brokers.
    """

    async def authenticate(self, credentials: Dict[str, Any]) -> "AuthToken":
        """Authenticate with broker and return access token"""
        ...

    async def refresh_token(self, refresh_token: str) -> "AuthToken":
        """Refresh expired access token"""
        ...

    async def revoke_token(self, access_token: str) -> bool:
        """Revoke access token"""
        ...


class IBrokerAccountReader(Protocol):
    """
    Interface for reading broker account data.
    Responsibility: Read-only operations on broker account.
    """

    async def get_buying_power(self, account_id: str) -> float:
        """Get available buying power"""
        ...

    async def get_portfolio(self, account_id: str) -> List["PortfolioPosition"]:
        """Get current portfolio positions"""
        ...

    async def get_order_history(
        self,
        account_id: str,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
    ) -> List["OrderRecord"]:
        """Get historical orders"""
        ...


class IBrokerOrderExecutor(Protocol):
    """
    Interface for executing orders on broker.
    Responsibility: Order execution operations.
    """

    async def place_order(self, order: "OrderRequest") -> "OrderResult":
        """Place a new order"""
        ...

    async def cancel_order(self, order_id: str) -> bool:
        """Cancel an existing order"""
        ...

    async def get_order_status(self, order_id: str) -> OrderStatus:
        """Get current order status"""
        ...


class IBrokerMarketData(Protocol):
    """
    Interface for market data from broker.
    Responsibility: Real-time and historical market data.
    """

    async def get_quote(self, symbol: str) -> "StockQuote":
        """Get current stock quote"""
        ...

    async def get_quotes(self, symbols: List[str]) -> List["StockQuote"]:
        """Get multiple stock quotes"""
        ...


# ============================================================================
# BROKER ADAPTER INTERFACE (Dependency Inversion Principle)
# ============================================================================


class IBrokerAdapter(Protocol):
    """
    Unified interface for broker operations.
    Combines all broker-related interfaces for convenience.
    Implementations should delegate to specialized components.
    """

    @property
    def broker_type(self) -> BrokerType:
        """Get broker type"""
        ...

    @property
    def authenticator(self) -> IBrokerAuthenticator:
        """Get authenticator component"""
        ...

    @property
    def account_reader(self) -> IBrokerAccountReader:
        """Get account reader component"""
        ...

    @property
    def order_executor(self) -> IBrokerOrderExecutor:
        """Get order executor component"""
        ...

    @property
    def market_data(self) -> IBrokerMarketData:
        """Get market data component"""
        ...


# ============================================================================
# VIRTUAL LEDGER INTERFACES
# ============================================================================


class IVirtualLedgerReader(Protocol):
    """
    Interface for reading virtual ledger data.
    """

    async def get_virtual_balance(self, user_id: str, group_id: str) -> float:
        """Get user's virtual balance in a group"""
        ...

    async def get_virtual_positions(
        self, user_id: str, group_id: str
    ) -> List["VirtualPosition"]:
        """Get user's virtual positions in a group"""
        ...

    async def get_group_ledger(self, group_id: str) -> "GroupLedger":
        """Get complete ledger for a group"""
        ...


class IVirtualLedgerWriter(Protocol):
    """
    Interface for writing to virtual ledger.
    """

    async def record_allocation(
        self, group_id: str, allocations: List["LedgerAllocation"]
    ) -> bool:
        """Record position allocations after order execution"""
        ...

    async def transfer_ownership(
        self,
        group_id: str,
        from_user_id: str,
        to_user_id: str,
        symbol: str,
        quantity: int,
    ) -> bool:
        """Transfer virtual ownership between users"""
        ...


# ============================================================================
# REPOSITORY INTERFACES (Persistence abstraction)
# ============================================================================


class IUserRepository(Protocol):
    """Repository interface for User aggregate"""

    async def get_by_id(self, user_id: str) -> Optional["User"]: ...

    async def get_by_email(self, email: str) -> Optional["User"]: ...

    async def save(self, user: "User") -> "User": ...

    async def delete(self, user_id: str) -> bool: ...


class IBrokerAccountRepository(Protocol):
    """Repository interface for BrokerAccount aggregate"""

    async def get_by_id(self, account_id: str) -> Optional["BrokerAccount"]: ...

    async def get_by_user_id(self, user_id: str) -> List["BrokerAccount"]: ...

    async def save(self, account: "BrokerAccount") -> "BrokerAccount": ...

    async def delete(self, account_id: str) -> bool: ...


class IGroupRepository(Protocol):
    """Repository interface for Group aggregate"""

    async def get_by_id(self, group_id: str) -> Optional["Group"]: ...

    async def get_by_user_id(self, user_id: str) -> List["Group"]: ...

    async def save(self, group: "Group") -> "Group": ...

    async def delete(self, group_id: str) -> bool: ...


class IVirtualLedgerRepository(Protocol):
    """Repository interface for VirtualLedger aggregate"""

    async def get_by_group_id(self, group_id: str) -> Optional["GroupLedger"]: ...

    async def save(self, ledger: "GroupLedger") -> "GroupLedger": ...

    async def get_user_positions(
        self, user_id: str, group_id: str
    ) -> List["VirtualPosition"]: ...


# ============================================================================
# CACHE INTERFACE
# ============================================================================


class ICacheService(Protocol):
    """Interface for caching service (Redis)"""

    async def get(self, key: str) -> Optional[Any]: ...

    async def set(self, key: str, value: Any, ttl_seconds: int = 300) -> bool: ...

    async def delete(self, key: str) -> bool: ...

    async def exists(self, key: str) -> bool: ...


# ============================================================================
# EVENT INTERFACES (For future event-driven architecture)
# ============================================================================


class IEventPublisher(Protocol):
    """Interface for publishing domain events"""

    async def publish(self, event: "DomainEvent") -> None: ...


class IEventSubscriber(Protocol):
    """Interface for subscribing to domain events"""

    async def subscribe(self, event_type: str, handler: "EventHandler") -> None: ...


# Forward references for type hints (will be defined in domain models)
AuthToken = Any
PortfolioPosition = Any
OrderRecord = Any
OrderRequest = Any
OrderResult = Any
StockQuote = Any
VirtualPosition = Any
GroupLedger = Any
LedgerAllocation = Any
User = Any
BrokerAccount = Any
Group = Any
DomainEvent = Any
EventHandler = Any
