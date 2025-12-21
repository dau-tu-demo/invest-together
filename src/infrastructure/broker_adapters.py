"""
Mock Broker Adapter implementation for testing/demo.
Simulates broker API responses.
"""

from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from uuid import uuid4
import random
import asyncio

from src.core.interfaces import (
    BrokerType,
    OrderSide,
    OrderStatus,
    OrderType,
    IBrokerAuthenticator,
    IBrokerAccountReader,
    IBrokerOrderExecutor,
    IBrokerMarketData,
)
from src.domain.broker import (
    AuthToken,
    PortfolioPosition,
    StockQuote,
    OrderRequest,
    OrderResult,
    OrderRecord,
)


class MockBrokerAuthenticator:
    """Mock implementation of IBrokerAuthenticator"""

    def __init__(self, broker_type: BrokerType = BrokerType.MOCK):
        self._broker_type = broker_type

    async def authenticate(self, credentials: Dict[str, Any]) -> AuthToken:
        """Simulate authentication - always succeeds for demo"""
        await asyncio.sleep(0.1)  # Simulate network delay

        return AuthToken(
            access_token=f"mock_token_{uuid4().hex[:16]}",
            refresh_token=f"mock_refresh_{uuid4().hex[:16]}",
            expires_at=datetime.utcnow() + timedelta(hours=8),
            token_type="Bearer",
        )

    async def refresh_token(self, refresh_token: str) -> AuthToken:
        """Simulate token refresh"""
        await asyncio.sleep(0.05)

        return AuthToken(
            access_token=f"mock_token_{uuid4().hex[:16]}",
            refresh_token=f"mock_refresh_{uuid4().hex[:16]}",
            expires_at=datetime.utcnow() + timedelta(hours=8),
            token_type="Bearer",
        )

    async def revoke_token(self, access_token: str) -> bool:
        """Simulate token revocation"""
        await asyncio.sleep(0.05)
        return True


class MockBrokerAccountReader:
    """Mock implementation of IBrokerAccountReader"""

    def __init__(self):
        # Simulated portfolio data
        self._mock_portfolios: Dict[str, List[PortfolioPosition]] = {}
        self._mock_buying_power: Dict[str, float] = {}
        self._mock_orders: Dict[str, List[OrderRecord]] = {}

    def set_mock_data(
        self, account_id: str, buying_power: float, positions: List[PortfolioPosition]
    ) -> None:
        """Set mock data for an account"""
        self._mock_buying_power[account_id] = buying_power
        self._mock_portfolios[account_id] = positions

    async def get_buying_power(self, account_id: str) -> float:
        await asyncio.sleep(0.05)
        return self._mock_buying_power.get(
            account_id, 100_000_000.0
        )  # Default 100M VND

    async def get_portfolio(self, account_id: str) -> List[PortfolioPosition]:
        await asyncio.sleep(0.1)

        if account_id in self._mock_portfolios:
            return self._mock_portfolios[account_id]

        # Return sample portfolio
        return [
            PortfolioPosition(
                symbol="VNM",
                quantity=100,
                avg_cost=75000,
                current_price=78000,
                market_value=7_800_000,
                unrealized_pnl=300_000,
                unrealized_pnl_percent=4.0,
            ),
            PortfolioPosition(
                symbol="FPT",
                quantity=200,
                avg_cost=85000,
                current_price=92000,
                market_value=18_400_000,
                unrealized_pnl=1_400_000,
                unrealized_pnl_percent=8.24,
            ),
            PortfolioPosition(
                symbol="HPG",
                quantity=500,
                avg_cost=28000,
                current_price=26500,
                market_value=13_250_000,
                unrealized_pnl=-750_000,
                unrealized_pnl_percent=-5.36,
            ),
        ]

    async def get_order_history(
        self,
        account_id: str,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
    ) -> List[OrderRecord]:
        await asyncio.sleep(0.1)
        return self._mock_orders.get(account_id, [])


class MockBrokerOrderExecutor:
    """Mock implementation of IBrokerOrderExecutor"""

    def __init__(self):
        self._orders: Dict[str, OrderResult] = {}
        self._success_rate = 0.95  # 95% success rate

    async def place_order(self, order: OrderRequest) -> OrderResult:
        """Simulate order placement"""
        await asyncio.sleep(0.2)  # Simulate network delay

        order_id = str(uuid4())

        # Simulate occasional failures
        if random.random() > self._success_rate:
            result = OrderResult(
                order_id=order_id,
                status=OrderStatus.REJECTED,
                message="Simulated rejection for testing",
            )
        else:
            # Simulate successful order
            result = OrderResult(
                order_id=order_id,
                status=OrderStatus.FILLED,
                filled_quantity=order.quantity,
                filled_price=order.price or self._get_mock_price(order.symbol),
                broker_order_id=f"MOCK_{order_id[:8]}",
                executed_at=datetime.utcnow(),
            )

        self._orders[order_id] = result
        return result

    async def cancel_order(self, order_id: str) -> bool:
        """Simulate order cancellation"""
        await asyncio.sleep(0.1)

        if order_id in self._orders:
            self._orders[order_id] = OrderResult(
                order_id=order_id, status=OrderStatus.CANCELLED
            )
            return True
        return False

    async def get_order_status(self, order_id: str) -> OrderStatus:
        """Get order status"""
        if order_id in self._orders:
            return self._orders[order_id].status
        return OrderStatus.PENDING

    def _get_mock_price(self, symbol: str) -> float:
        """Get mock price for a symbol"""
        mock_prices = {
            "VNM": 78000,
            "FPT": 92000,
            "HPG": 26500,
            "VIC": 45000,
            "VHM": 42000,
            "MSN": 68000,
            "VCB": 95000,
            "TCB": 32000,
            "MBB": 24000,
            "ACB": 26000,
        }
        return mock_prices.get(symbol, 50000)


class MockBrokerMarketData:
    """Mock implementation of IBrokerMarketData"""

    def __init__(self):
        self._base_prices = {
            "VNM": 78000,
            "FPT": 92000,
            "HPG": 26500,
            "VIC": 45000,
            "VHM": 42000,
            "MSN": 68000,
            "VCB": 95000,
            "TCB": 32000,
            "MBB": 24000,
            "ACB": 26000,
            "SSI": 28000,
            "VND": 18000,
            "GVR": 15000,
            "REE": 55000,
            "DPM": 35000,
        }

    async def get_quote(self, symbol: str) -> StockQuote:
        await asyncio.sleep(0.05)

        base_price = self._base_prices.get(symbol, 50000)
        # Add some random variation
        variation = random.uniform(-0.03, 0.03)
        price = base_price * (1 + variation)

        return StockQuote(
            symbol=symbol,
            price=round(price, 0),
            open=base_price,
            high=round(price * 1.02, 0),
            low=round(price * 0.98, 0),
            volume=random.randint(100000, 5000000),
            change=round(price - base_price, 0),
            change_percent=round(variation * 100, 2),
            timestamp=datetime.utcnow(),
        )

    async def get_quotes(self, symbols: List[str]) -> List[StockQuote]:
        """Get multiple quotes in parallel"""
        tasks = [self.get_quote(symbol) for symbol in symbols]
        return await asyncio.gather(*tasks)


class MockBrokerAdapter:
    """
    Mock Broker Adapter that combines all components.
    Implements IBrokerAdapter interface.
    """

    def __init__(self, broker_type: BrokerType = BrokerType.MOCK):
        self._broker_type = broker_type
        self._authenticator = MockBrokerAuthenticator(broker_type)
        self._account_reader = MockBrokerAccountReader()
        self._order_executor = MockBrokerOrderExecutor()
        self._market_data = MockBrokerMarketData()

    @property
    def broker_type(self) -> BrokerType:
        return self._broker_type

    @property
    def authenticator(self) -> MockBrokerAuthenticator:
        return self._authenticator

    @property
    def account_reader(self) -> MockBrokerAccountReader:
        return self._account_reader

    @property
    def order_executor(self) -> MockBrokerOrderExecutor:
        return self._order_executor

    @property
    def market_data(self) -> MockBrokerMarketData:
        return self._market_data
