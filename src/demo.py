"""
Demo script for SmartVest Platform.
Shows how to use the platform programmatically.
"""

import asyncio
from datetime import datetime

# Domain
from src.domain.user import User, Email, UserRole
from src.domain.group import (
    Group,
    GroupType,
    GroupSettings,
    VotingMechanism,
    AllocationMethod,
    MemberRole,
)
from src.domain.ledger import GroupLedger, LedgerAllocation
from src.core.interfaces import BrokerType, OrderSide, OrderType

# Infrastructure
from src.infrastructure.repositories import (
    InMemoryUserRepository,
    InMemoryBrokerAccountRepository,
    InMemoryGroupRepository,
    InMemoryVirtualLedgerRepository,
)
from src.infrastructure.cache import InMemoryCacheService

# Services
from src.services.user_service import UserService
from src.services.broker_service import BrokerIntegrationService
from src.services.group_service import GroupService
from src.services.ledger_service import VirtualLedgerService


def print_section(title: str):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


async def demo_foundation_layer():
    """
    Demonstrate the Foundation Layer:
    1. Multi-Broker Integration
    2. Virtual Ledger
    """

    print_section("🚀 SmartVest Foundation Layer Demo")

    # =========================================================================
    # Initialize Infrastructure (Dependency Injection)
    # =========================================================================
    print_section("1. Initializing Infrastructure (DI Container)")

    # Repositories
    user_repo = InMemoryUserRepository()
    broker_repo = InMemoryBrokerAccountRepository()
    group_repo = InMemoryGroupRepository()
    ledger_repo = InMemoryVirtualLedgerRepository()

    # Cache
    cache_service = InMemoryCacheService()

    # Services
    user_service = UserService(user_repo)
    broker_service = BrokerIntegrationService(broker_repo, cache_service)
    group_service = GroupService(group_repo, user_repo)
    ledger_service = VirtualLedgerService(ledger_repo, group_repo)

    print("✅ All services initialized with dependency injection")

    # =========================================================================
    # Create Users (Family scenario)
    # =========================================================================
    print_section("2. Creating Family Users")

    # Create parent (Bố)
    parent_result = await user_service.create_user(
        email="father@example.com",
        full_name="Nguyễn Văn Bố",
        role=UserRole.PARENT,
        phone="0901234567",
    )
    parent = parent_result.value
    await user_service.activate_user(parent.id)
    print(f"✅ Created parent: {parent.full_name} (ID: {parent.id[:8]}...)")

    # Create mother (Mẹ)
    mother_result = await user_service.create_user(
        email="mother@example.com",
        full_name="Trần Thị Mẹ",
        role=UserRole.ADULT,
        phone="0901234568",
    )
    mother = mother_result.value
    await user_service.activate_user(mother.id)
    print(f"✅ Created mother: {mother.full_name} (ID: {mother.id[:8]}...)")

    # Create child (Con)
    child_result = await user_service.create_user(
        email="child@example.com",
        full_name="Nguyễn Văn Con",
        role=UserRole.CHILD,
        date_of_birth=datetime(2012, 5, 15),
        parent_id=parent.id,
    )
    child = child_result.value
    await user_service.activate_user(child.id)
    print(
        f"✅ Created child: {child.full_name} (Age: {child.age}) (ID: {child.id[:8]}...)"
    )

    # =========================================================================
    # Connect Broker Account (Multi-Broker Integration)
    # =========================================================================
    print_section("3. Multi-Broker Integration")

    # Connect parent's broker account
    broker_result = await broker_service.connect_broker(
        user_id=parent.id,
        broker_type=BrokerType.MOCK,
        broker_account_id="TCBS123456",
        credentials={"username": "father", "password": "secret"},
    )
    broker_account = broker_result.value
    print(f"✅ Connected broker: {broker_account.broker_type.value}")
    print(f"   Account ID: {broker_account.broker_account_id}")
    print(f"   Buying Power: {broker_account.buying_power:,.0f} VND")

    # Get portfolio
    portfolio_result = await broker_service.get_portfolio(broker_account.id)
    if portfolio_result.is_success:
        print(f"   Portfolio ({len(portfolio_result.value)} positions):")
        for pos in portfolio_result.value:
            print(
                f"     - {pos.symbol}: {pos.quantity} shares @ {pos.current_price:,.0f}"
            )

    # Get real-time quote
    quote_result = await broker_service.get_quote("VNM")
    if quote_result.is_success:
        quote = quote_result.value
        print(f"\n📈 Real-time Quote: {quote.symbol}")
        print(f"   Price: {quote.price:,.0f} VND ({quote.change_percent:+.2f}%)")

    # =========================================================================
    # Create Family Group
    # =========================================================================
    print_section("4. Creating Family Investment Group")

    group_result = await group_service.create_family_group(
        name="Gia đình Nguyễn", parent_id=parent.id, description="Quỹ đầu tư gia đình"
    )
    family_group = group_result.value
    print(f"✅ Created family group: {family_group.name}")
    print(f"   Type: {family_group.group_type.value}")
    print(f"   Voting: {family_group.settings.voting_mechanism.value}")

    # Add mother to group
    await group_service.add_member(
        group_id=family_group.id,
        user_id=mother.id,
        role=MemberRole.LEADER,
        added_by=parent.id,
    )
    print(f"✅ Added {mother.full_name} as LEADER")

    # Add child to family group with daily limit
    await group_service.add_child_to_family(
        group_id=family_group.id,
        child_id=child.id,
        daily_limit=1_000_000,  # 1M VND daily limit
    )
    print(f"✅ Added {child.full_name} with 1,000,000 VND daily limit")

    # Get group members
    members_result = await group_service.get_group_members_with_details(family_group.id)
    if members_result.is_success:
        print(f"\n👥 Group Members ({len(members_result.value)}):")
        for m in members_result.value:
            limit = f" (Limit: {m['daily_limit']:,.0f})" if m.get("daily_limit") else ""
            print(f"   - {m['full_name']}: {m['role']}{limit}")

    # =========================================================================
    # Virtual Ledger - Track Ownership
    # =========================================================================
    print_section("5. Virtual Ledger (Sổ cái ảo)")

    # Create ledger for the group
    ledger_result = await ledger_service.create_ledger_for_group(
        group_id=family_group.id, owner_broker_account_id=broker_account.id
    )
    ledger = ledger_result.value
    print(f"✅ Created virtual ledger for group")

    # Add virtual balance for each member
    await ledger_service.add_virtual_balance(
        parent.id, family_group.id, 50_000_000, "Initial funding"
    )
    await ledger_service.add_virtual_balance(
        mother.id, family_group.id, 30_000_000, "Initial funding"
    )
    await ledger_service.add_virtual_balance(
        child.id, family_group.id, 5_000_000, "Lì xì Tết"
    )
    print("✅ Added virtual balances:")
    print(f"   - Bố: 50,000,000 VND")
    print(f"   - Mẹ: 30,000,000 VND")
    print(f"   - Con: 5,000,000 VND (Lì xì)")

    # Simulate a group order - allocate shares
    print("\n📊 Recording group order allocation...")

    # After order: 1000 HPG @ 26,500 VND
    allocations = [
        LedgerAllocation(user_id=parent.id, quantity=500, price=26500),
        LedgerAllocation(user_id=mother.id, quantity=300, price=26500),
        LedgerAllocation(user_id=child.id, quantity=200, price=26500),
    ]

    await ledger_service.record_order_allocation(
        group_id=family_group.id,
        symbol="HPG",
        allocations=allocations,
        order_id="ORDER_123",
    )

    print("✅ Recorded allocation (1000 HPG total):")
    print(f"   - Bố: 500 shares (13,250,000 VND)")
    print(f"   - Mẹ: 300 shares (7,950,000 VND)")
    print(f"   - Con: 200 shares (5,300,000 VND)")

    # Get NAV for each user
    print("\n💰 Portfolio NAV:")

    for user, name in [(parent, "Bố"), (mother, "Mẹ"), (child, "Con")]:
        nav_result = await ledger_service.calculate_user_nav(
            user_id=user.id,
            group_id=family_group.id,
            current_prices={"HPG": 27000},  # Giá hiện tại
        )
        if nav_result.is_success:
            nav = nav_result.value
            print(f"   {name}:")
            print(f"     Cash: {nav['cash_balance']:,.0f} VND")
            print(f"     Stocks: {nav['total_market_value']:,.0f} VND")
            print(
                f"     P&L: {nav['total_unrealized_pnl']:+,.0f} ({nav['total_unrealized_pnl_percent']:+.2f}%)"
            )
            print(f"     Total NAV: {nav['total_nav']:,.0f} VND")

    # Record a gift (Lì xì chứng khoán)
    print("\n🎁 Recording stock gift (Lì xì)...")
    await ledger_service.record_gift(
        group_id=family_group.id,
        to_user_id=child.id,
        symbol="VNM",
        quantity=10,
        price=78000,
        from_user_id=parent.id,
        note="Lì xì chứng khoán từ Bố",
    )
    print("✅ Bố gifted 10 VNM shares to Con (780,000 VND)")

    # =========================================================================
    # Place an order through broker
    # =========================================================================
    print_section("6. Order Execution")

    order_result = await broker_service.place_order(
        account_id=broker_account.id,
        symbol="FPT",
        side=OrderSide.BUY,
        quantity=50,
        order_type=OrderType.LIMIT,
        price=92000,
    )

    if order_result.is_success:
        order = order_result.value
        print(f"✅ Order placed successfully!")
        print(f"   Order ID: {order.order_id[:8]}...")
        print(f"   Status: {order.status.value}")
        print(f"   Filled: {order.filled_quantity} @ {order.filled_price:,.0f}")

    # =========================================================================
    # Summary
    # =========================================================================
    print_section("✨ Demo Complete!")

    print(
        """
    The SmartVest Foundation Layer provides:
    
    ✅ SOLID Principles Applied:
       - Single Responsibility: Each service handles one domain
       - Open/Closed: Easily extend with new brokers
       - Liskov Substitution: Protocol-based interfaces
       - Interface Segregation: Small, focused interfaces
       - Dependency Inversion: Services depend on abstractions
    
    ✅ Multi-Broker Integration:
       - Connect to multiple brokers (TCBS, SSI, VNDirect)
       - Real-time portfolio and buying power sync
       - Order execution with validation
    
    ✅ Virtual Ledger:
       - Track virtual ownership within groups
       - Support for allocations, transfers, and gifts
       - NAV calculation per user
    
    ✅ Family Invest Features:
       - Parent-child account hierarchy
       - Daily spending limits for children
       - Gift (Lì xì) functionality
    
    To run the API server:
       uvicorn smartvest.api.app:app --reload
    
    API Documentation:
       http://localhost:8000/docs
    """
    )


if __name__ == "__main__":
    asyncio.run(demo_foundation_layer())
