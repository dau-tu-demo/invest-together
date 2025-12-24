# 🚀 SmartVest - Invest Together Platform

> **Non-custodial Social & Family Investing Platform**  
> Nền tảng đầu tư xã hội và gia đình phi lưu ký

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![Architecture](https://img.shields.io/badge/Architecture-Clean%20Architecture-orange.svg)](#kiến-trúc)
[![SOLID](https://img.shields.io/badge/Principles-SOLID-purple.svg)](#solid-principles)

---

## 📋 Mục Lục

- [Tổng Quan](#-tổng-quan)
- [Tính Năng Chính](#-tính-năng-chính)
- [Kiến Trúc](#-kiến-trúc)
- [Cấu Trúc Thư Mục](#-cấu-trúc-thư-mục)
- [Chi Tiết Từng Layer](#-chi-tiết-từng-layer)
  - [Core Layer](#1-core-layer-srccore)
  - [Domain Layer](#2-domain-layer-srcdomain)
  - [Infrastructure Layer](#3-infrastructure-layer-srcinfrastructure)
  - [Services Layer](#4-services-layer-srcservices)
  - [API Layer](#5-api-layer-srcapi)
- [SOLID Principles](#-solid-principles)
- [Cài Đặt & Chạy](#-cài-đặt--chạy)
- [API Documentation](#-api-documentation)
- [Demo](#-demo)

---

## 🌟 Tổng Quan

**SmartVest** là một nền tảng backend cho phép **đầu tư nhóm** theo mô hình **phi lưu ký (non-custodial)**. Tiền của người dùng luôn nằm trong tài khoản chứng khoán của chính họ, nền tảng chỉ **theo dõi và phân bổ quyền sở hữu ảo** giữa các thành viên trong nhóm.

### Khái Niệm Chính

| Thuật Ngữ | Giải Thích |
|-----------|------------|
| **Non-custodial** | Tiền và chứng khoán luôn nằm trong tài khoản broker của người dùng |
| **Virtual Ledger** | Sổ cái ảo theo dõi quyền sở hữu trong nhóm |
| **Group Investing** | Đầu tư theo nhóm với cơ chế biểu quyết |
| **Family Invest** | Cha mẹ quản lý đầu tư cùng con cái |

---

## ✨ Tính Năng Chính

### 1. 🏦 Multi-Broker Integration (Tích hợp đa nhà môi giới)
- Kết nối với nhiều CTCK: **TCBS, SSI, VNDirect**
- Đồng bộ danh mục và sức mua real-time
- Thực hiện lệnh mua/bán thông qua broker

### 2. 📊 Virtual Ledger (Sổ cái ảo)
- Theo dõi quyền sở hữu ảo trong nhóm
- Hỗ trợ phân bổ, chuyển nhượng, tặng quà
- Tính NAV (Net Asset Value) cho từng thành viên

### 3. 👥 Group Investing (Đầu tư nhóm)
- 4 loại nhóm: **Friends, Couple, Family, Community**
- 3 cơ chế biểu quyết: **Unanimous, Majority, Follow Leader**
- 3 phương thức phân bổ: **Equal Amount, Equal Percent, Custom**

### 4. 👨‍👩‍👧 Family Invest (Đầu tư gia đình)
- Phân cấp tài khoản cha-con
- Giới hạn chi tiêu hàng ngày cho trẻ
- Tính năng **Lì xì chứng khoán** 🎁

---

## 🏗 Kiến Trúc

Project sử dụng **Clean Architecture** kết hợp **Domain-Driven Design (DDD)**:

```
┌─────────────────────────────────────────────────────────────┐
│                        API Layer                            │
│              (FastAPI Routes, Schemas)                      │
├─────────────────────────────────────────────────────────────┤
│                     Services Layer                          │
│         (Business Logic, Use Cases)                         │
├─────────────────────────────────────────────────────────────┤
│                    Domain Layer                             │
│        (Entities, Value Objects, Aggregates)                │
├─────────────────────────────────────────────────────────────┤
│                  Infrastructure Layer                       │
│      (Repositories, Broker Adapters, Cache)                 │
├─────────────────────────────────────────────────────────────┤
│                      Core Layer                             │
│        (Base Classes, Interfaces, Exceptions)               │
└─────────────────────────────────────────────────────────────┘
```

### Luồng Dữ Liệu

```
Request → API Route → Service → Domain Entity → Repository → Database/Broker
                         ↓
                    Result Monad
                         ↓
Response ← API Route ← Service
```

---

## 📁 Cấu Trúc Thư Mục

```
invest-together-backend/
│
├── run_demo.py                 # Script chạy demo
├── README.md                   # Tài liệu này
│
└── src/
    ├── __init__.py             # Version và metadata
    ├── demo.py                 # Demo script chi tiết
    ├── requirements.txt        # Dependencies
    │
    ├── core/                   # 🔷 Core Layer - Nền tảng
    │   ├── __init__.py
    │   ├── base.py             # Base classes (Entity, ValueObject, Result)
    │   ├── interfaces.py       # Protocols/Interfaces (ISP, DIP)
    │   └── exceptions.py       # Custom exceptions
    │
    ├── domain/                 # 🔶 Domain Layer - Business Logic
    │   ├── __init__.py
    │   ├── user.py             # User aggregate root
    │   ├── group.py            # Group aggregate root
    │   ├── ledger.py           # Virtual Ledger aggregate
    │   └── broker.py           # Broker account aggregate
    │
    ├── infrastructure/         # 🔷 Infrastructure Layer - External
    │   ├── __init__.py
    │   ├── repositories.py     # In-memory repositories
    │   ├── broker_adapters.py  # Mock broker adapters
    │   └── cache.py            # Cache service
    │
    ├── services/               # 🟢 Services Layer - Use Cases
    │   ├── __init__.py
    │   ├── user_service.py     # User management
    │   ├── broker_service.py   # Broker integration
    │   ├── group_service.py    # Group management
    │   └── ledger_service.py   # Virtual ledger
    │
    └── api/                    # 🟣 API Layer - Interface
        ├── __init__.py
        ├── app.py              # FastAPI application
        ├── dependencies.py     # DI Container
        ├── schemas.py          # Pydantic schemas
        │
        └── routes/             # API Routes
            ├── __init__.py
            ├── users.py        # /api/v1/users
            ├── brokers.py      # /api/v1/brokers
            ├── groups.py       # /api/v1/groups
            └── ledger.py       # /api/v1/ledger
```

---

## 📚 Chi Tiết Từng Layer

### 1. Core Layer (`src/core/`)

Layer nền tảng chứa các base classes và interfaces.

#### 📄 `base.py` - Base Classes

| Class | Mô Tả |
|-------|-------|
| `Entity` | Base class cho entities có identity và lifecycle |
| `ValueObject` | Base class cho immutable value objects |
| `AggregateRoot` | Base class cho aggregate roots (DDD pattern) |
| `DomainEvent` | Base class cho domain events |
| `Result[T]` | Result monad cho error handling (Railway Pattern) |
| `DataMasker` | Utility để mask dữ liệu nhạy cảm |

```python
# Result Monad usage
result = await service.create_user(...)
if result.is_success:
    user = result.value
else:
    error = result.error
```

#### 📄 `interfaces.py` - Protocols/Interfaces

**Broker Interfaces (ISP - Interface Segregation):**

| Interface | Trách Nhiệm |
|-----------|-------------|
| `IBrokerAuthenticator` | Xác thực OAuth2 với broker |
| `IBrokerAccountReader` | Đọc thông tin tài khoản (buying power, portfolio) |
| `IBrokerOrderExecutor` | Thực hiện lệnh mua/bán |
| `IBrokerMarketData` | Lấy báo giá real-time |
| `IBrokerAdapter` | Unified interface kết hợp tất cả |

**Repository Interfaces (DIP - Dependency Inversion):**

| Interface | Entity |
|-----------|--------|
| `IUserRepository` | User |
| `IBrokerAccountRepository` | BrokerAccount |
| `IGroupRepository` | Group |
| `IVirtualLedgerRepository` | GroupLedger |

**Other Interfaces:**

| Interface | Mô Tả |
|-----------|-------|
| `ICacheService` | Caching (Redis) |
| `IEventPublisher` | Publish domain events |
| `IEventSubscriber` | Subscribe domain events |

**Enums:**

| Enum | Values |
|------|--------|
| `BrokerType` | TCBS, SSI, VNDIRECT, MOCK |
| `OrderSide` | BUY, SELL |
| `OrderStatus` | PENDING, SUBMITTED, FILLED, CANCELLED, REJECTED... |
| `OrderType` | MARKET, LIMIT, ATO, ATC |

#### 📄 `exceptions.py` - Custom Exceptions

```
SmartVestException (Base)
├── BrokerException
│   ├── BrokerAuthenticationError
│   ├── BrokerConnectionError
│   ├── BrokerOrderError
│   └── InsufficientBuyingPowerError
├── ValidationException
│   ├── InvalidOrderError
│   └── InvalidSymbolError
├── LedgerException
│   ├── InsufficientVirtualBalanceError
│   └── PositionNotFoundError
└── AuthorizationException
    ├── GroupAccessDeniedError
    └── NotGroupOwnerError
```

---

### 2. Domain Layer (`src/domain/`)

Layer chứa business logic và domain models.

#### 📄 `user.py` - User Domain

**Enums:**

| Enum | Values | Mô Tả |
|------|--------|-------|
| `UserRole` | ADULT, PARENT, CHILD, ADMIN | Vai trò người dùng |
| `AccountStatus` | ACTIVE, INACTIVE, SUSPENDED, PENDING_VERIFICATION | Trạng thái tài khoản |

**Value Objects:**

| Class | Properties | Validation |
|-------|------------|------------|
| `Email` | `value: str` | Phải chứa @ |
| `PhoneNumber` | `value: str`, `country_code: str` | Format VN: +84 |

**User Aggregate Root:**

```python
class User(AggregateRoot):
    # Properties
    email: Email
    full_name: str
    role: UserRole
    phone: Optional[PhoneNumber]
    date_of_birth: Optional[datetime]
    parent_id: Optional[str]  # Cho child accounts
    status: AccountStatus
    broker_account_ids: List[str]
    group_ids: List[str]
    
    # Computed
    is_child: bool
    is_parent: bool
    age: Optional[int]
    
    # Methods
    activate(), suspend()
    add_broker_account(), remove_broker_account()
    join_group(), leave_group()
    update_profile()
    to_dict(), from_dict()
```

#### 📄 `group.py` - Group Domain

**Enums:**

| Enum | Values | Mô Tả |
|------|--------|-------|
| `GroupType` | FRIENDS, COUPLE, FAMILY, COMMUNITY | Loại nhóm |
| `VotingMechanism` | UNANIMOUS, MAJORITY, FOLLOW_LEADER | Cơ chế biểu quyết |
| `MemberRole` | OWNER, LEADER, MEMBER, FOLLOWER, CHILD | Vai trò trong nhóm |
| `AllocationMethod` | EQUAL_AMOUNT, EQUAL_PERCENT, CUSTOM | Phương thức phân bổ |

**Data Classes:**

```python
@dataclass
class GroupMember:
    user_id: str
    role: MemberRole
    broker_account_id: Optional[str]
    allocation_percent: float
    daily_limit: Optional[float]  # Cho children
    joined_at: datetime
    is_active: bool

@dataclass
class GroupSettings:
    voting_mechanism: VotingMechanism
    allocation_method: AllocationMethod
    majority_threshold: float = 0.5
    veto_window_seconds: int = 30
    require_broker_link: bool = True
    blacklist_symbols: List[str] = []
    max_position_percent: float = 0.2
```

**Group Aggregate Root:**

```python
class Group(AggregateRoot):
    # Properties
    name: str
    group_type: GroupType
    owner_id: str
    description: Optional[str]
    settings: GroupSettings
    members: List[GroupMember]
    ledger_id: Optional[str]
    
    # Methods
    add_member(), remove_member()
    update_member_role()
    link_broker_account()
    set_child_daily_limit()
    update_settings()
    is_symbol_allowed()
```

**Default Settings theo Group Type:**

| GroupType | Voting | Allocation |
|-----------|--------|------------|
| FRIENDS | MAJORITY | EQUAL_AMOUNT |
| COUPLE | UNANIMOUS | EQUAL_PERCENT |
| FAMILY | FOLLOW_LEADER | CUSTOM |
| COMMUNITY | FOLLOW_LEADER | EQUAL_PERCENT |

#### 📄 `ledger.py` - Virtual Ledger Domain

**Enums:**

| Enum | Values |
|------|--------|
| `LedgerEntryType` | ALLOCATION, TRANSFER, ADJUSTMENT, GIFT |

**Data Classes:**

```python
@dataclass
class VirtualPosition:
    user_id: str
    symbol: str
    quantity: int
    avg_cost: float
    allocated_at: datetime
    
    @property
    def total_cost(self) -> float

@dataclass
class LedgerEntry:
    id: str
    entry_type: LedgerEntryType
    user_id: str
    symbol: str
    quantity: int  # Positive = credit, Negative = debit
    price: float
    reference_order_id: Optional[str]
    note: Optional[str]
    created_at: datetime

@dataclass
class LedgerAllocation:
    user_id: str
    quantity: int
    price: float
```

**GroupLedger Aggregate Root:**

```python
class GroupLedger(AggregateRoot):
    # Properties
    group_id: str
    owner_broker_account_id: str
    positions: Dict[user_id, Dict[symbol, VirtualPosition]]
    entries: List[LedgerEntry]
    virtual_balances: Dict[user_id, float]
    
    # Methods
    get_user_positions(), get_position()
    get_virtual_balance(), add_to_virtual_balance()
    record_allocation()  # Sau khi order filled
    transfer_ownership() # Chuyển nhượng
    record_gift()        # Lì xì chứng khoán
    get_summary()
```

**Ví dụ Virtual Ledger:**

```
Tài khoản broker của Bố có 1000 cổ HPG
Virtual Ledger ghi nhận:
- Bố: 500 cổ HPG (avg: 26,500 VND)
- Mẹ: 300 cổ HPG (avg: 26,500 VND)  
- Con: 200 cổ HPG (avg: 26,500 VND)

→ Tiền thật nằm trong TK broker của Bố
→ Quyền sở hữu ảo được tracking trong Ledger
```

#### 📄 `broker.py` - Broker Account Domain

**Enums:**

| Enum | Values |
|------|--------|
| `BrokerConnectionStatus` | CONNECTED, DISCONNECTED, TOKEN_EXPIRED, ERROR |

**Value Objects:**

```python
@dataclass(frozen=True)
class Money(ValueObject):
    amount: float
    currency: str = "VND"
    # Hỗ trợ +, -, *

@dataclass
class AuthToken:
    access_token: str
    refresh_token: Optional[str]
    expires_at: datetime
    token_type: str = "Bearer"
    
    @property
    def is_expired(self) -> bool

@dataclass
class PortfolioPosition:
    symbol: str
    quantity: int
    avg_cost: float
    current_price: float
    market_value: float
    unrealized_pnl: float
    unrealized_pnl_percent: float

@dataclass
class StockQuote:
    symbol: str
    price: float
    open, high, low: float
    volume: int
    change: float
    change_percent: float
    timestamp: datetime

@dataclass
class OrderRequest:
    account_id: str
    symbol: str
    side: OrderSide
    quantity: int
    order_type: OrderType
    price: Optional[float]
    
    def validate() -> List[str]

@dataclass
class OrderResult:
    order_id: str
    status: OrderStatus
    filled_quantity: int
    filled_price: Optional[float]
    message: Optional[str]
    executed_at: Optional[datetime]
```

**BrokerAccount Aggregate Root:**

```python
class BrokerAccount(AggregateRoot):
    # Properties
    user_id: str
    broker_type: BrokerType
    broker_account_id: str  # ID tại CTCK
    account_name: str
    connection_status: BrokerConnectionStatus
    auth_token: Optional[AuthToken]
    buying_power: float
    portfolio: List[PortfolioPosition]
    
    # Computed
    total_market_value: float
    total_unrealized_pnl: float
    
    # Methods
    connect(), disconnect()
    update_buying_power(), update_portfolio()
    get_position()
    has_sufficient_buying_power()
    has_sufficient_shares()
```

---

### 3. Infrastructure Layer (`src/infrastructure/`)

Layer chứa implementations cho external concerns.

#### 📄 `repositories.py` - In-Memory Repositories

Các implementation cho testing/demo. Production sẽ thay bằng PostgreSQL.

| Repository | Storage | Indexes |
|------------|---------|---------|
| `InMemoryUserRepository` | `Dict[id, User]` | email → user_id |
| `InMemoryBrokerAccountRepository` | `Dict[id, BrokerAccount]` | user_id → [account_ids] |
| `InMemoryGroupRepository` | `Dict[id, Group]` | user_id → [group_ids] |
| `InMemoryVirtualLedgerRepository` | `Dict[id, GroupLedger]` | group_id → ledger_id |

**Async + Thread-safe:**
```python
class InMemoryUserRepository:
    def __init__(self):
        self._users: Dict[str, User] = {}
        self._email_index: Dict[str, str] = {}
        self._lock = asyncio.Lock()
    
    async def save(self, user: User) -> User:
        async with self._lock:
            self._users[user.id] = user
            self._email_index[str(user.email).lower()] = user.id
        return user
```

#### 📄 `broker_adapters.py` - Mock Broker Adapters

Mock implementations cho testing. Production sẽ integrate với real broker APIs.

| Adapter | Mô Tả |
|---------|-------|
| `MockBrokerAuthenticator` | Simulate OAuth2 authentication |
| `MockBrokerAccountReader` | Return sample portfolio data |
| `MockBrokerOrderExecutor` | Simulate order execution (95% success rate) |
| `MockBrokerMarketData` | Return mock quotes với random variation |

**MockBrokerAdapter (Composite):**
```python
class MockBrokerAdapter:
    def __init__(self, broker_type: BrokerType):
        self._authenticator = MockBrokerAuthenticator()
        self._account_reader = MockBrokerAccountReader()
        self._order_executor = MockBrokerOrderExecutor()
        self._market_data = MockBrokerMarketData()
```

**Sample Quotes:**
```python
_base_prices = {
    "VNM": 78000, "FPT": 92000, "HPG": 26500,
    "VIC": 45000, "VCB": 95000, "TCB": 32000,
    "MBB": 24000, "ACB": 26000, "SSI": 28000, ...
}
```

#### 📄 `cache.py` - Cache Service

| Class | Mô Tả |
|-------|-------|
| `InMemoryCacheService` | In-memory cache với TTL support |
| `CacheKeyBuilder` | Helper để build consistent cache keys |

```python
class InMemoryCacheService:
    # Storage: key → (value, expires_at)
    async def get(key) → Optional[Any]
    async def set(key, value, ttl_seconds=300) → bool
    async def delete(key) → bool
    async def exists(key) → bool
    async def cleanup_expired() → int

class CacheKeyBuilder:
    PREFIX = "smartvest"
    
    @classmethod
    def user(cls, user_id) → "smartvest:user:{id}"
    def broker_account(account_id) → "smartvest:broker_account:{id}"
    def group(group_id) → "smartvest:group:{id}"
    def quote(symbol) → "smartvest:quote:{symbol}"
    def buying_power(account_id) → "smartvest:buying_power:{id}"
```

---

### 4. Services Layer (`src/services/`)

Layer chứa business logic và use cases.

#### 📄 `user_service.py` - User Service

```python
class UserService:
    def __init__(self, user_repository: InMemoryUserRepository)
    
    # Create & Read
    async def create_user(email, full_name, role, phone, dob, parent_id) → Result[User]
    async def get_user(user_id) → Result[User]
    async def get_user_by_email(email) → Result[User]
    
    # Update
    async def update_profile(user_id, full_name, phone) → Result[User]
    async def activate_user(user_id) → Result[User]
    
    # Family
    async def get_children(parent_id) → List[User]
    async def promote_to_parent(user_id) → Result[User]
```

**Validation:**
- Email phải unique
- Child account phải có parent_id
- Parent phải là ADULT hoặc PARENT role

#### 📄 `broker_service.py` - Broker Integration Service

```python
class BrokerIntegrationService:
    def __init__(self, account_repository, cache_service)
    
    # Connection
    async def connect_broker(user_id, broker_type, account_id, credentials) → Result[BrokerAccount]
    async def disconnect_broker(account_id) → Result[bool]
    async def sync_account(account_id) → Result[BrokerAccount]
    
    # Read (with caching)
    async def get_buying_power(account_id) → Result[float]  # Cached 1 min
    async def get_portfolio(account_id) → Result[List[PortfolioPosition]]
    async def get_quote(symbol) → Result[StockQuote]  # Cached 5 sec
    async def get_quotes(symbols) → Result[List[StockQuote]]
    
    # Order
    async def place_order(account_id, symbol, side, quantity, order_type, price) → Result[OrderResult]
    
    # List
    async def get_user_accounts(user_id) → List[BrokerAccount]
```

**Order Validation:**
- BUY: Kiểm tra buying power
- SELL: Kiểm tra số lượng cổ phiếu

#### 📄 `group_service.py` - Group Service

```python
class GroupService:
    def __init__(self, group_repository, user_repository)
    
    # CRUD
    async def create_group(name, group_type, owner_id, description, settings) → Result[Group]
    async def get_group(group_id) → Result[Group]
    async def get_user_groups(user_id) → List[Group]
    
    # Members
    async def add_member(group_id, user_id, role, added_by) → Result[Group]
    async def remove_member(group_id, user_id, removed_by) → Result[Group]
    async def update_member_role(group_id, user_id, new_role, updated_by) → Result[Group]
    async def get_group_members_with_details(group_id) → Result[List[Dict]]
    
    # Broker Link
    async def link_broker_account(group_id, user_id, broker_account_id) → Result[Group]
    
    # Settings
    async def update_settings(group_id, settings, updated_by) → Result[Group]
    async def set_child_daily_limit(group_id, child_id, daily_limit, set_by) → Result[Group]
    
    # Family
    async def create_family_group(name, parent_id, description) → Result[Group]
    async def add_child_to_family(group_id, child_id, daily_limit=1M) → Result[Group]
```

**Authorization:**
- Chỉ OWNER có thể remove members
- Chỉ OWNER/LEADER có thể add members
- Chỉ OWNER có thể change settings

#### 📄 `ledger_service.py` - Virtual Ledger Service

```python
class VirtualLedgerService:
    def __init__(self, ledger_repository, group_repository)
    
    # Create
    async def create_ledger_for_group(group_id, owner_broker_account_id) → Result[GroupLedger]
    
    # Read
    async def get_ledger(group_id) → Result[GroupLedger]
    async def get_user_positions(user_id, group_id) → Result[List[VirtualPosition]]
    async def get_virtual_balance(user_id, group_id) → Result[float]
    async def get_group_summary(group_id) → Result[Dict]
    
    # Write
    async def add_virtual_balance(user_id, group_id, amount, note) → Result[float]
    async def record_order_allocation(group_id, symbol, allocations, order_id) → Result[GroupLedger]
    async def transfer_ownership(group_id, from_user, to_user, symbol, qty, note) → Result[bool]
    async def record_gift(group_id, to_user, symbol, qty, price, from_user, note) → Result[bool]
    
    # Calculate
    async def calculate_user_nav(user_id, group_id, current_prices) → Result[Dict]
```

**NAV Calculation:**
```python
{
    "user_id": "...",
    "cash_balance": 36_750_000,
    "positions": [...],
    "total_market_value": 13_500_000,
    "total_cost": 13_250_000,
    "total_unrealized_pnl": 250_000,
    "total_unrealized_pnl_percent": 1.89,
    "total_nav": 50_250_000
}
```

---

### 5. API Layer (`src/api/`)

Layer chứa FastAPI application và REST endpoints.

#### 📄 `app.py` - FastAPI Application

```python
app = FastAPI(
    title="SmartVest API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Middlewares
- CORSMiddleware

# Routers
- /api/v1/users
- /api/v1/brokers
- /api/v1/groups
- /api/v1/ledger

# Health
- GET /health
- GET /
- GET /msadmin/health
- GET /msadmin/info
```

#### 📄 `dependencies.py` - Dependency Injection Container

```python
class Container:
    """Singleton DI Container"""
    
    # Repositories
    user_repository: InMemoryUserRepository
    broker_account_repository: InMemoryBrokerAccountRepository
    group_repository: InMemoryGroupRepository
    ledger_repository: InMemoryVirtualLedgerRepository
    
    # Infrastructure
    cache_service: InMemoryCacheService
    
    # Services
    user_service: UserService
    broker_service: BrokerIntegrationService
    group_service: GroupService
    ledger_service: VirtualLedgerService

# FastAPI Dependencies
def get_user_service() → UserService
def get_broker_service() → BrokerIntegrationService
def get_group_service() → GroupService
def get_ledger_service() → VirtualLedgerService
```

#### 📄 `schemas.py` - Pydantic Schemas

**Request Schemas:**

| Schema | Endpoint |
|--------|----------|
| `CreateUserRequest` | POST /users |
| `UpdateUserRequest` | PUT /users/{id} |
| `ConnectBrokerRequest` | POST /brokers/{user_id}/connect |
| `PlaceOrderRequest` | POST /brokers/{account_id}/orders |
| `CreateGroupRequest` | POST /groups |
| `AddMemberRequest` | POST /groups/{id}/members |
| `RecordAllocationRequest` | POST /ledger/{group_id}/allocate |
| `TransferOwnershipRequest` | POST /ledger/{group_id}/transfer |
| `RecordGiftRequest` | POST /ledger/{group_id}/gift |

**Response Schemas:**

| Schema | Mô Tả |
|--------|-------|
| `UserResponse` | User data |
| `BrokerAccountResponse` | Broker account data |
| `PortfolioPositionResponse` | Portfolio position |
| `StockQuoteResponse` | Stock quote |
| `OrderResultResponse` | Order result |
| `GroupResponse` | Group with members |
| `LedgerSummaryResponse` | Ledger summary |
| `UserNAVResponse` | User NAV calculation |
| `ApiResponse` | Generic wrapper |
| `HealthResponse` | Health check |

#### 📄 `routes/` - API Routes

**Users (`/api/v1/users`):**

| Method | Endpoint | Mô Tả |
|--------|----------|-------|
| POST | `/users` | Create user |
| GET | `/users/{user_id}` | Get user by ID |
| GET | `/users/email/{email}` | Get user by email |
| PUT | `/users/{user_id}` | Update profile |
| POST | `/users/{user_id}/activate` | Activate account |
| GET | `/users/{user_id}/children` | Get children |

**Brokers (`/api/v1/brokers`):**

| Method | Endpoint | Mô Tả |
|--------|----------|-------|
| POST | `/brokers/{user_id}/connect` | Connect broker |
| POST | `/brokers/{account_id}/disconnect` | Disconnect |
| POST | `/brokers/{account_id}/sync` | Sync data |
| GET | `/brokers/user/{user_id}` | Get user accounts |
| GET | `/brokers/{account_id}/buying-power` | Get buying power |
| GET | `/brokers/{account_id}/portfolio` | Get portfolio |
| GET | `/brokers/quotes/{symbol}` | Get quote |
| POST | `/brokers/quotes/batch` | Get multiple quotes |
| POST | `/brokers/{account_id}/orders` | Place order |

**Groups (`/api/v1/groups`):**

| Method | Endpoint | Mô Tả |
|--------|----------|-------|
| POST | `/groups` | Create group |
| GET | `/groups/{group_id}` | Get group |
| GET | `/groups/user/{user_id}` | Get user groups |
| POST | `/groups/{group_id}/members` | Add member |
| DELETE | `/groups/{group_id}/members/{user_id}` | Remove member |
| GET | `/groups/{group_id}/members` | Get members |
| POST | `.../link-broker` | Link broker |
| POST | `/groups/{group_id}/settings` | Update settings |
| POST | `.../daily-limit` | Set daily limit |
| POST | `/groups/family` | Create family group |
| POST | `.../add-child` | Add child |

**Ledger (`/api/v1/ledger`):**

| Method | Endpoint | Mô Tả |
|--------|----------|-------|
| POST | `/ledger/{group_id}/create` | Create ledger |
| GET | `/ledger/{group_id}` | Get summary |
| GET | `.../users/{user_id}/positions` | Get positions |
| GET | `.../users/{user_id}/balance` | Get balance |
| POST | `/ledger/{group_id}/balance` | Add balance |
| POST | `/ledger/{group_id}/allocate` | Record allocation |
| POST | `/ledger/{group_id}/transfer` | Transfer ownership |
| POST | `/ledger/{group_id}/gift` | Record gift |
| GET | `.../users/{user_id}/nav` | Calculate NAV |

---

## 🎯 SOLID Principles

Project tuân thủ nghiêm ngặt **SOLID Principles**:

### S - Single Responsibility Principle (SRP)
Mỗi class/service chỉ có một trách nhiệm duy nhất:
- `UserService` → Quản lý users
- `BrokerService` → Tích hợp broker
- `GroupService` → Quản lý groups
- `LedgerService` → Virtual ledger

### O - Open/Closed Principle (OCP)
Code open for extension, closed for modification:
- Thêm broker mới bằng cách implement `IBrokerAdapter`
- Thêm repository mới bằng cách implement interfaces
- Không cần sửa code hiện tại

### L - Liskov Substitution Principle (LSP)
Các implementations có thể thay thế nhau:
- `InMemoryUserRepository` → `PostgresUserRepository`
- `MockBrokerAdapter` → `TCBSBrokerAdapter`

### I - Interface Segregation Principle (ISP)
Interfaces nhỏ và focused:
- `IBrokerAuthenticator` → Chỉ authentication
- `IBrokerAccountReader` → Chỉ read operations
- `IBrokerOrderExecutor` → Chỉ order execution
- `IBrokerMarketData` → Chỉ market data

### D - Dependency Inversion Principle (DIP)
High-level modules depend on abstractions:
- Services depend on Repository interfaces
- Services depend on Adapter interfaces
- DI Container inject implementations

```python
# Service depends on abstraction
class UserService:
    def __init__(self, user_repository: IUserRepository):  # Interface
        self._user_repo = user_repository

# Container injects implementation
container._user_service = UserService(InMemoryUserRepository())
```

---

## 🚀 Cài Đặt & Chạy

### Requirements

- Python 3.10+
- pip

### Installation

```bash
# Clone repository
git clone <repository-url>
cd invest-together-backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
.\venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r src/requirements.txt
```

### Run Demo

```bash
python run_demo.py
```

Output:
```
============================================================
  🚀 SmartVest Foundation Layer Demo
============================================================

============================================================
  1. Initializing Infrastructure (DI Container)
============================================================
✅ All services initialized with dependency injection

============================================================
  2. Creating Family Users
============================================================
✅ Created parent: Nguyễn Văn Bố (ID: abc12345...)
✅ Created mother: Trần Thị Mẹ (ID: def67890...)
✅ Created child: Nguyễn Văn Con (Age: 12) (ID: ghi24680...)

... (tiếp tục demo)
```

### Run API Server

```bash
cd src
uvicorn api.app:app --reload
```

Server sẽ chạy tại: `http://localhost:8000`

---

## 📖 API Documentation

Sau khi chạy server, truy cập:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

### Example API Calls

**Create User:**
```bash
curl -X POST http://localhost:8000/api/v1/users \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "full_name": "Nguyen Van A",
    "role": "ADULT",
    "phone": "0901234567"
  }'
```

**Connect Broker:**
```bash
curl -X POST http://localhost:8000/api/v1/brokers/{user_id}/connect \
  -H "Content-Type: application/json" \
  -d '{
    "broker_type": "MOCK",
    "broker_account_id": "123456789",
    "credentials": {"username": "user", "password": "pass"}
  }'
```

**Get Stock Quote:**
```bash
curl http://localhost:8000/api/v1/brokers/quotes/VNM
```

**Place Order:**
```bash
curl -X POST http://localhost:8000/api/v1/brokers/{account_id}/orders \
  -H "Content-Type: application/json" \
  -d '{
    "symbol": "VNM",
    "side": "BUY",
    "quantity": 100,
    "order_type": "LIMIT",
    "price": 78000
  }'
```

---

## 🎬 Demo

File `src/demo.py` chứa demo đầy đủ các tính năng:

1. **Initialize Infrastructure** - Khởi tạo DI Container
2. **Create Family Users** - Tạo Bố, Mẹ, Con
3. **Multi-Broker Integration** - Kết nối broker, lấy portfolio
4. **Create Family Group** - Tạo nhóm đầu tư gia đình
5. **Virtual Ledger** - Track ownership, NAV calculation
6. **Order Execution** - Đặt lệnh mua/bán
7. **Stock Gift (Lì xì)** - Tặng cổ phiếu

```bash
python run_demo.py
```

---

## 📝 Notes

### Production Considerations

1. **Database**: Thay InMemory repositories bằng PostgreSQL
2. **Cache**: Thay InMemoryCache bằng Redis
3. **Broker Integration**: Implement real broker adapters
4. **Authentication**: Thêm JWT authentication
5. **Logging**: Thêm structured logging
6. **Monitoring**: Thêm metrics và tracing

### Future Features

- [ ] Real-time voting system
- [ ] WebSocket for live updates
- [ ] Push notifications
- [ ] Order history & reports
- [ ] Multi-currency support

---

## 📄 License

MIT License

---

## 👥 Contributors

SmartVest Team

---

**Made with ❤️ for Vietnamese investors**
