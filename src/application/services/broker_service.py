"""Broker Service - Application layer for broker integration.

Ports business logic from the old BrokerIntegrationService, now working
directly with SQLAlchemy models and raising domain exceptions.
"""

from datetime import datetime, timezone
from typing import Any
from uuid import UUID

import structlog

from src.application.dto.broker_dto import (
    BrokerAccountResponse,
    ConnectBrokerRequest,
    OrderResponse,
    PlaceOrderRequest,
    PortfolioPositionResponse,
    PortfolioResponse,
    QuoteResponse,
)
from src.core.exceptions import (
    BrokerConnectionError,
    BrokerOrderError,
    EntityNotFoundException,
    InsufficientBuyingPowerError,
    InvalidEntityStateException,
)
from src.domain.interfaces.broker import IBrokerAdapter
from src.domain.interfaces.repository import BrokerAccountRepositoryProtocol
from src.infrastructure.database.models.broker import BrokerAccountModel
from src.infrastructure.database.models.enums import BrokerConnectionStatus, BrokerType

logger = structlog.get_logger(__name__)


class BrokerService:
    """Service for broker account management and order execution."""

    def __init__(
        self,
        account_repository: BrokerAccountRepositoryProtocol,
        broker_adapters: dict[str, IBrokerAdapter] | None = None,
    ) -> None:
        self._account_repo = account_repository
        self._adapters: dict[str, IBrokerAdapter] = broker_adapters or {}

    def _get_adapter(self, broker_type: str) -> IBrokerAdapter:
        """Get broker adapter by type, fall back to mock."""
        adapter = self._adapters.get(broker_type) or self._adapters.get(BrokerType.MOCK)
        if not adapter:
            raise BrokerConnectionError(
                broker_type=broker_type,
                message=f"No adapter available for broker type: {broker_type}",
            )
        return adapter

    # =========================================================================
    # CONNECT / DISCONNECT
    # =========================================================================

    async def connect_broker(
        self, user_id: UUID, request: ConnectBrokerRequest
    ) -> BrokerAccountResponse:
        """Connect a broker account for a user."""
        adapter = self._get_adapter(request.broker_type)

        try:
            # Authenticate
            auth_result = await adapter.authenticator.authenticate(request.credentials)
            token = auth_result.get("access_token", "")
            expires_at_raw = auth_result.get("expires_at")
            expires_at = (
                datetime.fromisoformat(expires_at_raw)
                if isinstance(expires_at_raw, str)
                else expires_at_raw
            )

            # Create account record
            account = BrokerAccountModel(
                user_id=user_id,
                broker_type=request.broker_type,
                broker_account_id=request.broker_account_id,
                account_name=f"{request.broker_type} - {request.broker_account_id}",
            )
            account.mark_connected(auth_token=token, expires_at=expires_at)

            # Initial sync
            await self._sync_account_data(account, adapter)

            created = await self._account_repo.create(account)
            logger.info(
                "broker_connected",
                account_id=str(created.id),
                broker_type=request.broker_type,
            )
            return BrokerAccountResponse.model_validate(created)

        except Exception as e:
            raise BrokerConnectionError(
                broker_type=request.broker_type,
                message=f"Failed to connect broker: {e}",
            ) from e

    async def disconnect_broker(self, account_id: UUID) -> BrokerAccountResponse:
        """Disconnect a broker account."""
        account = await self._account_repo.get_by_id(account_id)
        if not account:
            raise EntityNotFoundException("BrokerAccount", str(account_id))

        # Revoke token if available
        if account.auth_token_encrypted:
            try:
                adapter = self._get_adapter(account.broker_type)
                await adapter.authenticator.revoke_token(account.auth_token_encrypted)
            except Exception:
                logger.warning(
                    "token_revocation_failed",
                    account_id=str(account_id),
                )

        account.mark_disconnected()
        updated = await self._account_repo.update(account)
        logger.info("broker_disconnected", account_id=str(account_id))
        return BrokerAccountResponse.model_validate(updated)

    # =========================================================================
    # SYNC
    # =========================================================================

    async def sync_account(self, account_id: UUID) -> BrokerAccountResponse:
        """Sync broker account data."""
        account = await self._account_repo.get_by_id(account_id)
        if not account:
            raise EntityNotFoundException("BrokerAccount", str(account_id))

        if not account.is_connected:
            raise InvalidEntityStateException("Account is not connected")

        adapter = self._get_adapter(account.broker_type)
        await self._sync_account_data(account, adapter)
        updated = await self._account_repo.update(account)
        return BrokerAccountResponse.model_validate(updated)

    async def _sync_account_data(
        self, account: BrokerAccountModel, adapter: IBrokerAdapter
    ) -> None:
        """Internal: sync buying power and portfolio from broker."""
        buying_power = await adapter.account_reader.get_buying_power(
            account.broker_account_id
        )
        positions = await adapter.account_reader.get_portfolio(
            account.broker_account_id
        )
        portfolio_data = [p if isinstance(p, dict) else p.to_dict() for p in positions]
        account.update_sync(buying_power=buying_power, portfolio=portfolio_data)

    # =========================================================================
    # READ
    # =========================================================================

    async def get_user_accounts(self, user_id: UUID) -> list[BrokerAccountResponse]:
        """Get all broker accounts for a user."""
        accounts = await self._account_repo.get_by_user(user_id)
        return [BrokerAccountResponse.model_validate(a) for a in accounts]

    async def get_buying_power(self, account_id: UUID) -> float:
        """Get buying power for a broker account."""
        account = await self._account_repo.get_by_id(account_id)
        if not account:
            raise EntityNotFoundException("BrokerAccount", str(account_id))
        return account.buying_power

    async def get_portfolio(self, account_id: UUID) -> PortfolioResponse:
        """Get portfolio for a broker account."""
        account = await self._account_repo.get_by_id(account_id)
        if not account:
            raise EntityNotFoundException("BrokerAccount", str(account_id))

        raw_positions = account.portfolio or []
        positions = []
        total_mv = 0.0
        for p in raw_positions:
            pos = PortfolioPositionResponse(
                symbol=p.get("symbol", ""),
                quantity=p.get("quantity", 0),
                avg_cost=p.get("avg_cost", 0.0),
                current_price=p.get("current_price", 0.0),
                market_value=p.get("market_value", 0.0),
                unrealized_pnl=p.get("unrealized_pnl", 0.0),
                unrealized_pnl_percent=p.get("unrealized_pnl_percent", 0.0),
            )
            total_mv += pos.market_value
            positions.append(pos)

        return PortfolioResponse(
            account_id=account.id,
            positions=positions,
            total_market_value=total_mv,
            buying_power=account.buying_power,
        )

    # =========================================================================
    # MARKET DATA
    # =========================================================================

    async def get_quote(self, symbol: str, broker_type: str = BrokerType.MOCK) -> QuoteResponse:
        """Get a stock quote."""
        adapter = self._get_adapter(broker_type)
        quote = await adapter.market_data.get_quote(symbol)

        return QuoteResponse(
            symbol=quote.symbol if hasattr(quote, "symbol") else symbol,
            price=quote.price if hasattr(quote, "price") else quote.get("price", 0),
            open=quote.open if hasattr(quote, "open") else quote.get("open", 0),
            high=quote.high if hasattr(quote, "high") else quote.get("high", 0),
            low=quote.low if hasattr(quote, "low") else quote.get("low", 0),
            volume=quote.volume if hasattr(quote, "volume") else quote.get("volume", 0),
            change=quote.change if hasattr(quote, "change") else quote.get("change", 0),
            change_percent=quote.change_percent if hasattr(quote, "change_percent") else quote.get("change_percent", 0),
            timestamp=quote.timestamp if hasattr(quote, "timestamp") else datetime.now(timezone.utc),
        )

    async def get_quotes(self, symbols: list[str], broker_type: str = BrokerType.MOCK) -> list[QuoteResponse]:
        """Get multiple stock quotes."""
        results = []
        for symbol in symbols:
            quote = await self.get_quote(symbol, broker_type)
            results.append(quote)
        return results

    # =========================================================================
    # ORDER EXECUTION
    # =========================================================================

    async def place_order(
        self, account_id: UUID, request: PlaceOrderRequest
    ) -> OrderResponse:
        """Place an order through broker."""
        account = await self._account_repo.get_by_id(account_id)
        if not account:
            raise EntityNotFoundException("BrokerAccount", str(account_id))

        if not account.is_connected:
            raise InvalidEntityStateException("Account is not connected")

        # Validate buying power for BUY
        if request.side.lower() == "buy":
            order_value = (request.price or 0) * request.quantity
            if account.buying_power < order_value:
                raise InsufficientBuyingPowerError(
                    broker_type=account.broker_type,
                    required=order_value,
                    available=account.buying_power,
                )

        # Validate shares for SELL
        if request.side.lower() == "sell":
            portfolio = account.portfolio or []
            position = next(
                (p for p in portfolio if p.get("symbol") == request.symbol), None
            )
            if not position or position.get("quantity", 0) < request.quantity:
                raise BrokerOrderError(
                    broker_type=account.broker_type,
                    message=f"Insufficient shares of {request.symbol} to sell",
                )

        adapter = self._get_adapter(account.broker_type)

        try:
            result = await adapter.order_executor.place_order({
                "account_id": account.broker_account_id,
                "symbol": request.symbol,
                "side": request.side,
                "quantity": request.quantity,
                "order_type": request.order_type,
                "price": request.price,
            })

            # Sync after order
            await self._sync_account_data(account, adapter)
            await self._account_repo.update(account)

            return OrderResponse(
                order_id=result.get("order_id", ""),
                status=result.get("status", "submitted"),
                filled_quantity=result.get("filled_quantity", 0),
                filled_price=result.get("filled_price"),
                message=result.get("message"),
                executed_at=result.get("executed_at"),
            )

        except Exception as e:
            raise BrokerOrderError(
                broker_type=account.broker_type,
                message=f"Order execution failed: {e}",
            ) from e
