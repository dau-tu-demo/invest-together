"""Broker adapter protocol definitions.

Defines interfaces for broker integration following ISP (Interface Segregation Principle).
"""

from typing import Any, Protocol, runtime_checkable
from datetime import datetime

from src.infrastructure.database.models.enums import BrokerType, OrderStatus


@runtime_checkable
class IBrokerAuthenticator(Protocol):
    """Interface for broker authentication."""

    async def authenticate(self, credentials: dict[str, Any]) -> dict[str, Any]:
        """Authenticate with broker and return auth token data."""
        ...

    async def refresh_token(self, refresh_token: str) -> dict[str, Any]:
        """Refresh expired access token."""
        ...

    async def revoke_token(self, access_token: str) -> bool:
        """Revoke access token."""
        ...


@runtime_checkable
class IBrokerAccountReader(Protocol):
    """Interface for reading broker account data."""

    async def get_buying_power(self, account_id: str) -> float:
        """Get available buying power."""
        ...

    async def get_portfolio(self, account_id: str) -> list[dict[str, Any]]:
        """Get current portfolio positions."""
        ...

    async def get_order_history(
        self,
        account_id: str,
        from_date: datetime | None = None,
        to_date: datetime | None = None,
    ) -> list[dict[str, Any]]:
        """Get historical orders."""
        ...


@runtime_checkable
class IBrokerOrderExecutor(Protocol):
    """Interface for executing orders on broker."""

    async def place_order(self, order: dict[str, Any]) -> dict[str, Any]:
        """Place a new order."""
        ...

    async def cancel_order(self, order_id: str) -> bool:
        """Cancel an existing order."""
        ...

    async def get_order_status(self, order_id: str) -> OrderStatus:
        """Get current order status."""
        ...


@runtime_checkable
class IBrokerMarketData(Protocol):
    """Interface for market data from broker."""

    async def get_quote(self, symbol: str) -> dict[str, Any]:
        """Get current stock quote."""
        ...

    async def get_quotes(self, symbols: list[str]) -> list[dict[str, Any]]:
        """Get multiple stock quotes."""
        ...


@runtime_checkable
class IBrokerAdapter(Protocol):
    """Unified interface for broker operations.

    Combines all broker-related interfaces for convenience.
    """

    @property
    def broker_type(self) -> BrokerType:
        """Get broker type."""
        ...

    @property
    def authenticator(self) -> IBrokerAuthenticator:
        """Get authenticator component."""
        ...

    @property
    def account_reader(self) -> IBrokerAccountReader:
        """Get account reader component."""
        ...

    @property
    def order_executor(self) -> IBrokerOrderExecutor:
        """Get order executor component."""
        ...

    @property
    def market_data(self) -> IBrokerMarketData:
        """Get market data component."""
        ...
