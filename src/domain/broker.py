"""
Domain Models - Broker Account and Trading related entities
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum

from src.core.base import Entity, AggregateRoot, ValueObject
from src.core.interfaces import BrokerType, OrderSide, OrderStatus, OrderType


class BrokerConnectionStatus(str, Enum):
    """Status of broker connection"""
    CONNECTED = "CONNECTED"
    DISCONNECTED = "DISCONNECTED"
    TOKEN_EXPIRED = "TOKEN_EXPIRED"
    ERROR = "ERROR"


@dataclass(frozen=True)
class Money(ValueObject):
    """Money value object with currency"""
    amount: float
    currency: str = "VND"
    
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return False
        return self.amount == other.amount and self.currency == other.currency
    
    def __hash__(self) -> int:
        return hash((self.amount, self.currency))
    
    def __add__(self, other: "Money") -> "Money":
        if self.currency != other.currency:
            raise ValueError("Cannot add money with different currencies")
        return Money(self.amount + other.amount, self.currency)
    
    def __sub__(self, other: "Money") -> "Money":
        if self.currency != other.currency:
            raise ValueError("Cannot subtract money with different currencies")
        return Money(self.amount - other.amount, self.currency)
    
    def __mul__(self, multiplier: float) -> "Money":
        return Money(self.amount * multiplier, self.currency)
    
    def __str__(self) -> str:
        return f"{self.amount:,.0f} {self.currency}"


@dataclass
class AuthToken:
    """Authentication token for broker API"""
    access_token: str
    refresh_token: Optional[str]
    expires_at: datetime
    token_type: str = "Bearer"
    
    @property
    def is_expired(self) -> bool:
        return datetime.utcnow() >= self.expires_at
    
    def to_dict(self) -> dict:
        return {
            "access_token": self.access_token,
            "refresh_token": self.refresh_token,
            "expires_at": self.expires_at.isoformat(),
            "token_type": self.token_type
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "AuthToken":
        return cls(
            access_token=data["access_token"],
            refresh_token=data.get("refresh_token"),
            expires_at=datetime.fromisoformat(data["expires_at"]),
            token_type=data.get("token_type", "Bearer")
        )


@dataclass
class PortfolioPosition:
    """A single position in a portfolio"""
    symbol: str
    quantity: int
    avg_cost: float
    current_price: float
    market_value: float
    unrealized_pnl: float
    unrealized_pnl_percent: float
    
    @property
    def total_cost(self) -> float:
        return self.avg_cost * self.quantity
    
    def to_dict(self) -> dict:
        return {
            "symbol": self.symbol,
            "quantity": self.quantity,
            "avg_cost": self.avg_cost,
            "current_price": self.current_price,
            "market_value": self.market_value,
            "unrealized_pnl": self.unrealized_pnl,
            "unrealized_pnl_percent": self.unrealized_pnl_percent
        }


@dataclass
class StockQuote:
    """Real-time stock quote"""
    symbol: str
    price: float
    open: float
    high: float
    low: float
    volume: int
    change: float
    change_percent: float
    timestamp: datetime
    
    def to_dict(self) -> dict:
        return {
            "symbol": self.symbol,
            "price": self.price,
            "open": self.open,
            "high": self.high,
            "low": self.low,
            "volume": self.volume,
            "change": self.change,
            "change_percent": self.change_percent,
            "timestamp": self.timestamp.isoformat()
        }


@dataclass
class OrderRequest:
    """Request to place an order"""
    account_id: str
    symbol: str
    side: OrderSide
    quantity: int
    order_type: OrderType = OrderType.LIMIT
    price: Optional[float] = None  # Required for LIMIT orders
    
    def validate(self) -> List[str]:
        """Validate order request, return list of errors"""
        errors = []
        if self.quantity <= 0:
            errors.append("Quantity must be positive")
        if self.order_type == OrderType.LIMIT and not self.price:
            errors.append("Price is required for LIMIT orders")
        if self.price and self.price <= 0:
            errors.append("Price must be positive")
        return errors
    
    def to_dict(self) -> dict:
        return {
            "account_id": self.account_id,
            "symbol": self.symbol,
            "side": self.side.value,
            "quantity": self.quantity,
            "order_type": self.order_type.value,
            "price": self.price
        }


@dataclass
class OrderResult:
    """Result of an order execution"""
    order_id: str
    status: OrderStatus
    filled_quantity: int = 0
    filled_price: Optional[float] = None
    message: Optional[str] = None
    broker_order_id: Optional[str] = None
    executed_at: Optional[datetime] = None
    
    @property
    def is_successful(self) -> bool:
        return self.status in [OrderStatus.SUBMITTED, OrderStatus.FILLED, OrderStatus.PARTIALLY_FILLED]
    
    def to_dict(self) -> dict:
        return {
            "order_id": self.order_id,
            "status": self.status.value,
            "filled_quantity": self.filled_quantity,
            "filled_price": self.filled_price,
            "message": self.message,
            "broker_order_id": self.broker_order_id,
            "executed_at": self.executed_at.isoformat() if self.executed_at else None
        }


@dataclass
class OrderRecord:
    """Historical order record"""
    order_id: str
    symbol: str
    side: OrderSide
    quantity: int
    price: float
    status: OrderStatus
    order_type: OrderType
    filled_quantity: int
    filled_price: Optional[float]
    created_at: datetime
    updated_at: datetime
    
    def to_dict(self) -> dict:
        return {
            "order_id": self.order_id,
            "symbol": self.symbol,
            "side": self.side.value,
            "quantity": self.quantity,
            "price": self.price,
            "status": self.status.value,
            "order_type": self.order_type.value,
            "filled_quantity": self.filled_quantity,
            "filled_price": self.filled_price,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }


class BrokerAccount(AggregateRoot):
    """
    Broker Account aggregate root.
    Represents a user's account at a securities company.
    """
    
    def __init__(
        self,
        user_id: str,
        broker_type: BrokerType,
        broker_account_id: str,  # Account ID at the broker
        account_name: Optional[str] = None,
        id: Optional[str] = None
    ):
        super().__init__(id)
        self._user_id = user_id
        self._broker_type = broker_type
        self._broker_account_id = broker_account_id
        self._account_name = account_name or f"{broker_type.value} Account"
        self._connection_status = BrokerConnectionStatus.DISCONNECTED
        self._auth_token: Optional[AuthToken] = None
        self._last_sync_at: Optional[datetime] = None
        self._buying_power: float = 0.0
        self._portfolio: List[PortfolioPosition] = []
    
    @property
    def user_id(self) -> str:
        return self._user_id
    
    @property
    def broker_type(self) -> BrokerType:
        return self._broker_type
    
    @property
    def broker_account_id(self) -> str:
        return self._broker_account_id
    
    @property
    def account_name(self) -> str:
        return self._account_name
    
    @property
    def connection_status(self) -> BrokerConnectionStatus:
        return self._connection_status
    
    @property
    def is_connected(self) -> bool:
        return self._connection_status == BrokerConnectionStatus.CONNECTED
    
    @property
    def auth_token(self) -> Optional[AuthToken]:
        return self._auth_token
    
    @property
    def last_sync_at(self) -> Optional[datetime]:
        return self._last_sync_at
    
    @property
    def buying_power(self) -> float:
        return self._buying_power
    
    @property
    def portfolio(self) -> List[PortfolioPosition]:
        return self._portfolio.copy()
    
    @property
    def total_market_value(self) -> float:
        return sum(p.market_value for p in self._portfolio)
    
    @property
    def total_unrealized_pnl(self) -> float:
        return sum(p.unrealized_pnl for p in self._portfolio)
    
    def connect(self, auth_token: AuthToken) -> None:
        """Connect to broker with auth token"""
        self._auth_token = auth_token
        self._connection_status = BrokerConnectionStatus.CONNECTED
        self.touch()
    
    def disconnect(self) -> None:
        """Disconnect from broker"""
        self._auth_token = None
        self._connection_status = BrokerConnectionStatus.DISCONNECTED
        self.touch()
    
    def mark_token_expired(self) -> None:
        """Mark token as expired"""
        self._connection_status = BrokerConnectionStatus.TOKEN_EXPIRED
        self.touch()
    
    def update_buying_power(self, buying_power: float) -> None:
        """Update buying power after sync"""
        self._buying_power = buying_power
        self._last_sync_at = datetime.utcnow()
        self.touch()
    
    def update_portfolio(self, positions: List[PortfolioPosition]) -> None:
        """Update portfolio after sync"""
        self._portfolio = positions
        self._last_sync_at = datetime.utcnow()
        self.touch()
    
    def get_position(self, symbol: str) -> Optional[PortfolioPosition]:
        """Get position for a specific symbol"""
        for position in self._portfolio:
            if position.symbol == symbol:
                return position
        return None
    
    def has_sufficient_buying_power(self, amount: float) -> bool:
        """Check if account has sufficient buying power"""
        return self._buying_power >= amount
    
    def has_sufficient_shares(self, symbol: str, quantity: int) -> bool:
        """Check if account has sufficient shares to sell"""
        position = self.get_position(symbol)
        return position is not None and position.quantity >= quantity
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self._user_id,
            "broker_type": self._broker_type.value,
            "broker_account_id": self._broker_account_id,
            "account_name": self._account_name,
            "connection_status": self._connection_status.value,
            "last_sync_at": self._last_sync_at.isoformat() if self._last_sync_at else None,
            "buying_power": self._buying_power,
            "portfolio": [p.to_dict() for p in self._portfolio],
            "total_market_value": self.total_market_value,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "BrokerAccount":
        account = cls(
            id=data.get("id"),
            user_id=data["user_id"],
            broker_type=BrokerType(data["broker_type"]),
            broker_account_id=data["broker_account_id"],
            account_name=data.get("account_name")
        )
        account._connection_status = BrokerConnectionStatus(
            data.get("connection_status", "DISCONNECTED")
        )
        account._buying_power = data.get("buying_power", 0.0)
        if data.get("last_sync_at"):
            account._last_sync_at = datetime.fromisoformat(data["last_sync_at"])
        return account
