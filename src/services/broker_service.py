"""
Broker Integration Service.
Handles all broker-related operations with caching and error handling.
"""

from typing import Optional, List, Dict, Any
from datetime import datetime

from src.core.base import Result
from src.core.interfaces import BrokerType, OrderSide, OrderType, OrderStatus
from src.core.exceptions import (
    BrokerAuthenticationError,
    BrokerConnectionError,
    BrokerOrderError,
    InsufficientBuyingPowerError,
)
from src.domain.broker import (
    BrokerAccount,
    AuthToken,
    PortfolioPosition,
    StockQuote,
    OrderRequest,
    OrderResult,
)
from src.infrastructure.broker_adapters import MockBrokerAdapter
from src.infrastructure.repositories import InMemoryBrokerAccountRepository
from src.infrastructure.cache import InMemoryCacheService, CacheKeyBuilder


class BrokerIntegrationService:
    """
    Service for broker integration.
    Follows Single Responsibility Principle - handles broker operations only.
    """

    def __init__(
        self,
        account_repository: InMemoryBrokerAccountRepository,
        cache_service: InMemoryCacheService,
    ):
        self._account_repo = account_repository
        self._cache = cache_service
        self._adapters: Dict[BrokerType, MockBrokerAdapter] = {
            BrokerType.MOCK: MockBrokerAdapter(BrokerType.MOCK),
            BrokerType.TCBS: MockBrokerAdapter(BrokerType.TCBS),
            BrokerType.SSI: MockBrokerAdapter(BrokerType.SSI),
            BrokerType.VNDIRECT: MockBrokerAdapter(BrokerType.VNDIRECT),
        }

    def get_adapter(self, broker_type: BrokerType) -> MockBrokerAdapter:
        """Get broker adapter by type"""
        return self._adapters.get(broker_type, self._adapters[BrokerType.MOCK])

    async def connect_broker(
        self,
        user_id: str,
        broker_type: BrokerType,
        broker_account_id: str,
        credentials: Dict[str, Any],
    ) -> Result[BrokerAccount]:
        """
        Connect a broker account for a user.
        """
        try:
            adapter = self.get_adapter(broker_type)

            # Authenticate with broker
            auth_token = await adapter.authenticator.authenticate(credentials)

            # Create broker account entity
            account = BrokerAccount(
                user_id=user_id,
                broker_type=broker_type,
                broker_account_id=broker_account_id,
                account_name=f"{broker_type.value} - {broker_account_id}",
            )
            account.connect(auth_token)

            # Sync initial data
            await self._sync_account_data(account)

            # Save to repository
            await self._account_repo.save(account)

            return Result.ok(account)

        except Exception as e:
            return Result.fail(f"Failed to connect broker: {str(e)}")

    async def disconnect_broker(self, account_id: str) -> Result[bool]:
        """Disconnect a broker account"""
        account = await self._account_repo.get_by_id(account_id)
        if not account:
            return Result.fail("Account not found")

        try:
            adapter = self.get_adapter(account.broker_type)
            if account.auth_token:
                await adapter.authenticator.revoke_token(
                    account.auth_token.access_token
                )

            account.disconnect()
            await self._account_repo.save(account)

            # Clear cache
            await self._cache.delete(CacheKeyBuilder.buying_power(account_id))
            await self._cache.delete(CacheKeyBuilder.portfolio(account_id))

            return Result.ok(True)

        except Exception as e:
            return Result.fail(f"Failed to disconnect: {str(e)}")

    async def sync_account(self, account_id: str) -> Result[BrokerAccount]:
        """Sync account data from broker"""
        account = await self._account_repo.get_by_id(account_id)
        if not account:
            return Result.fail("Account not found")

        if not account.is_connected:
            return Result.fail("Account is not connected")

        try:
            await self._sync_account_data(account)
            await self._account_repo.save(account)
            return Result.ok(account)

        except Exception as e:
            return Result.fail(f"Sync failed: {str(e)}")

    async def _sync_account_data(self, account: BrokerAccount) -> None:
        """Internal method to sync account data"""
        adapter = self.get_adapter(account.broker_type)

        # Sync buying power
        buying_power = await adapter.account_reader.get_buying_power(
            account.broker_account_id
        )
        account.update_buying_power(buying_power)
        await self._cache.set(
            CacheKeyBuilder.buying_power(account.id),
            buying_power,
            ttl_seconds=60,  # Cache for 1 minute
        )

        # Sync portfolio
        positions = await adapter.account_reader.get_portfolio(
            account.broker_account_id
        )
        account.update_portfolio(positions)
        await self._cache.set(
            CacheKeyBuilder.portfolio(account.id),
            [p.to_dict() for p in positions],
            ttl_seconds=60,
        )

    async def get_buying_power(self, account_id: str) -> Result[float]:
        """Get buying power (cached)"""
        # Try cache first
        cached = await self._cache.get(CacheKeyBuilder.buying_power(account_id))
        if cached is not None:
            return Result.ok(cached)

        account = await self._account_repo.get_by_id(account_id)
        if not account:
            return Result.fail("Account not found")

        if not account.is_connected:
            return Result.ok(account.buying_power)  # Return last known value

        # Sync and return
        await self._sync_account_data(account)
        return Result.ok(account.buying_power)

    async def get_portfolio(self, account_id: str) -> Result[List[PortfolioPosition]]:
        """Get portfolio positions (cached)"""
        account = await self._account_repo.get_by_id(account_id)
        if not account:
            return Result.fail("Account not found")

        if not account.is_connected:
            return Result.ok(account.portfolio)

        # Sync and return
        await self._sync_account_data(account)
        return Result.ok(account.portfolio)

    async def get_quote(
        self, symbol: str, broker_type: BrokerType = BrokerType.MOCK
    ) -> Result[StockQuote]:
        """Get stock quote (cached)"""
        # Try cache first
        cached = await self._cache.get(CacheKeyBuilder.quote(symbol))
        if cached is not None:
            return Result.ok(
                StockQuote(**cached) if isinstance(cached, dict) else cached
            )

        try:
            adapter = self.get_adapter(broker_type)
            quote = await adapter.market_data.get_quote(symbol)

            # Cache the quote
            await self._cache.set(
                CacheKeyBuilder.quote(symbol),
                quote.to_dict(),
                ttl_seconds=5,  # Short TTL for real-time data
            )

            return Result.ok(quote)

        except Exception as e:
            return Result.fail(f"Failed to get quote: {str(e)}")

    async def get_quotes(
        self, symbols: List[str], broker_type: BrokerType = BrokerType.MOCK
    ) -> Result[List[StockQuote]]:
        """Get multiple stock quotes"""
        try:
            adapter = self.get_adapter(broker_type)
            quotes = await adapter.market_data.get_quotes(symbols)

            # Cache each quote
            for quote in quotes:
                await self._cache.set(
                    CacheKeyBuilder.quote(quote.symbol), quote.to_dict(), ttl_seconds=5
                )

            return Result.ok(quotes)

        except Exception as e:
            return Result.fail(f"Failed to get quotes: {str(e)}")

    async def place_order(
        self,
        account_id: str,
        symbol: str,
        side: OrderSide,
        quantity: int,
        order_type: OrderType = OrderType.LIMIT,
        price: Optional[float] = None,
    ) -> Result[OrderResult]:
        """Place an order through broker"""
        account = await self._account_repo.get_by_id(account_id)
        if not account:
            return Result.fail("Account not found")

        if not account.is_connected:
            return Result.fail("Account is not connected")

        # Validate buying power for BUY orders
        if side == OrderSide.BUY:
            order_value = (price or 0) * quantity
            if not account.has_sufficient_buying_power(order_value):
                return Result.fail(
                    f"Insufficient buying power. Required: {order_value:,.0f}, "
                    f"Available: {account.buying_power:,.0f}"
                )

        # Validate shares for SELL orders
        if side == OrderSide.SELL:
            if not account.has_sufficient_shares(symbol, quantity):
                return Result.fail(f"Insufficient shares to sell")

        try:
            adapter = self.get_adapter(account.broker_type)

            order_request = OrderRequest(
                account_id=account.broker_account_id,
                symbol=symbol,
                side=side,
                quantity=quantity,
                order_type=order_type,
                price=price,
            )

            # Validate order request
            errors = order_request.validate()
            if errors:
                return Result.fail("; ".join(errors))

            # Execute order
            result = await adapter.order_executor.place_order(order_request)

            # Sync account after order
            await self._sync_account_data(account)
            await self._account_repo.save(account)

            return Result.ok(result)

        except Exception as e:
            return Result.fail(f"Order failed: {str(e)}")

    async def get_user_accounts(self, user_id: str) -> List[BrokerAccount]:
        """Get all broker accounts for a user"""
        return await self._account_repo.get_by_user_id(user_id)
