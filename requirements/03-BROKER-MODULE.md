# MODULE 03: BROKER INTEGRATION

| **Module** | Broker Integration |
| :--- | :--- |
| **Version** | 1.0 |
| **Status** | Draft |
| **Priority** | P0 - Critical |
| **Owner** | Backend Team |

---

## 📋 MỤC LỤC

1. [Tổng quan Module](#1-tổng-quan-module)
2. [Supported Brokers](#2-supported-brokers)
3. [Use Cases](#3-use-cases)
4. [Data Models](#4-data-models)
5. [API Specifications](#5-api-specifications)
6. [Broker Adapter Interface](#6-broker-adapter-interface)
7. [Workflows](#7-workflows)
8. [Business Rules](#8-business-rules)
9. [Error Handling](#9-error-handling)
10. [Test Cases](#10-test-cases)
11. [Security Requirements](#11-security-requirements)

---

## 1. TỔNG QUAN MODULE

### 1.1. Mục đích
Module Broker Integration là lớp kết nối giữa SmartVest và các Công ty Chứng khoán (CTCK):
- Xác thực với broker APIs (OAuth2)
- Đồng bộ dữ liệu tài khoản real-time
- Lấy thông tin thị trường (Market Data)
- Thực thi lệnh giao dịch
- Quản lý token và session với broker

### 1.2. Kiến trúc Non-Custodial

```
┌─────────────────────────────────────────────────────────────────────┐
│                        SmartVest Platform                           │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    Broker Service Layer                       │  │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌─────────┐ │  │
│  │  │    TCBS    │  │    SSI     │  │  VNDirect  │  │  MOCK   │ │  │
│  │  │  Adapter   │  │  Adapter   │  │  Adapter   │  │ Adapter │ │  │
│  │  └─────┬──────┘  └─────┬──────┘  └─────┬──────┘  └────┬────┘ │  │
│  └────────┼───────────────┼───────────────┼──────────────┼──────┘  │
└───────────┼───────────────┼───────────────┼──────────────┼─────────┘
            │               │               │              │
            ▼               ▼               ▼              ▼
      ┌─────────┐     ┌─────────┐     ┌─────────┐    ┌─────────┐
      │  TCBS   │     │   SSI   │     │VNDirect │    │  Mock   │
      │  API    │     │   API   │     │   API   │    │  Server │
      └─────────┘     └─────────┘     └─────────┘    └─────────┘
            │               │               │
            ▼               ▼               ▼
      ┌─────────────────────────────────────────┐
      │     User's Broker Accounts              │
      │     (Tiền & CK nằm tại đây)             │
      └─────────────────────────────────────────┘
```

### 1.3. Core Principles
1. **Non-Custodial**: SmartVest không giữ tiền/CK của user
2. **Zero-Knowledge**: Không lưu password CTCK, chỉ lưu encrypted OAuth tokens
3. **Real-time Sync**: Đồng bộ data với latency < 500ms
4. **Atomic Execution**: Group orders executed within 500ms spread

---

## 2. SUPPORTED BROKERS

### 2.1. Broker Types

| Broker | Code | Status | API Type | OAuth | Notes |
|--------|------|--------|----------|-------|-------|
| TCBS | TCBS | Phase 2 | REST | Yes | Premium partner |
| SSI | SSI | Phase 2 | REST + WS | Yes | Market data focus |
| VNDirect | VNDIRECT | Phase 2 | REST | Yes | Retail focus |
| **Mock** | MOCK | Available | REST | Yes | Development/Demo |

### 2.2. Mock Broker
Mock broker được sử dụng cho:
- Development và testing
- Demo cho investors
- UI/UX testing
- Integration testing

Mock broker có đầy đủ features như real broker:
- Fake portfolio data
- Simulated order execution
- Random price fluctuations
- Configurable latency

---

## 3. USE CASES

### UC-BRK-001: Kết nối tài khoản Broker

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-BRK-001 |
| **Name** | Connect Broker Account |
| **Actor** | User |
| **Priority** | P0 |
| **Precondition** | User có tài khoản CTCK, account SmartVest ACTIVE |
| **Postcondition** | Broker account linked, data synced |

**Main Flow:**
1. User chọn CTCK muốn kết nối
2. System redirect đến broker OAuth page
3. User đăng nhập và authorize
4. Broker redirect về SmartVest với auth code
5. System exchange code → tokens
6. System lưu encrypted tokens
7. System sync initial data (portfolio, balance)
8. System trả về success

**Alternative Flow:**
- 3a. User cancel OAuth → Return to app
- 4a. Auth code expired → Retry OAuth
- 7a. Sync failed → Mark account pending, retry later

---

### UC-BRK-002: Ngắt kết nối Broker

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-BRK-002 |
| **Name** | Disconnect Broker Account |
| **Actor** | User |
| **Priority** | P0 |
| **Precondition** | Broker account connected |
| **Postcondition** | Account disconnected, tokens revoked |

**Main Flow:**
1. User request disconnect
2. System check không có pending orders
3. System revoke tokens tại broker
4. System delete local token storage
5. System unlink broker account
6. System notify user success

**Blocking Conditions:**
- Pending orders với broker này
- Active group positions using this account

---

### UC-BRK-003: Đồng bộ dữ liệu tài khoản

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-BRK-003 |
| **Name** | Sync Account Data |
| **Actor** | System (automatic) / User (manual) |
| **Priority** | P0 |
| **Precondition** | Broker account connected |
| **Postcondition** | Local data updated |

**Sync Data:**
- Buying Power (Sức mua)
- Portfolio Positions
- Order History (recent)
- Account Info

**Sync Schedule:**
- Real-time: During trading hours (9:00-15:00)
- Hourly: Outside trading hours
- Manual: On user request

---

### UC-BRK-004: Lấy thông tin thị trường

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-BRK-004 |
| **Name** | Get Market Data |
| **Actor** | User |
| **Priority** | P0 |
| **Precondition** | None (public data) |
| **Postcondition** | Quote data returned |

**Data Available:**
- Stock Quote (current price, volume, change)
- Intraday chart
- Order book (bid/ask)
- Historical prices

---

### UC-BRK-005: Đặt lệnh đơn lẻ

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-BRK-005 |
| **Name** | Place Individual Order |
| **Actor** | User |
| **Priority** | P0 |
| **Precondition** | Broker connected, sufficient buying power |
| **Postcondition** | Order placed at broker |

**Main Flow:**
1. User submit order request
2. System validate order
3. System check buying power
4. System submit to broker API
5. System track order status
6. System notify user

**Order Types:**
- LIMIT: Lệnh giới hạn
- MARKET: Lệnh thị trường (ATO/ATC)
- ATO: At The Open
- ATC: At The Close

---

### UC-BRK-006: Theo dõi trạng thái lệnh

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-BRK-006 |
| **Name** | Track Order Status |
| **Actor** | User |
| **Priority** | P0 |
| **Precondition** | Order placed |
| **Postcondition** | Status updated |

**Order Status Flow:**
```
PENDING → SUBMITTED → PARTIAL_FILLED → FILLED
                   └→ REJECTED
                   └→ CANCELLED
```

---

### UC-BRK-007: Hủy lệnh

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-BRK-007 |
| **Name** | Cancel Order |
| **Actor** | User |
| **Priority** | P0 |
| **Precondition** | Order PENDING or PARTIAL_FILLED |
| **Postcondition** | Order cancelled |

---

### UC-BRK-008: Refresh Token

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-BRK-008 |
| **Name** | Refresh Broker Token |
| **Actor** | System (automatic) |
| **Priority** | P0 |
| **Precondition** | Token near expiry |
| **Postcondition** | New token stored |

---

## 4. DATA MODELS

### 4.1. Broker Account Entity

```python
class BrokerAccount(AggregateRoot):
    """Represents a user's broker account connection"""
    
    id: str                           # UUID
    user_id: str                      # Owner
    broker_type: BrokerType           # TCBS, SSI, VNDIRECT, MOCK
    broker_account_id: str            # Account ID at broker
    broker_account_name: str          # Display name
    
    # Connection Status
    status: BrokerConnectionStatus    # CONNECTED, DISCONNECTED, ERROR
    last_sync_at: Optional[datetime]
    sync_error: Optional[str]
    
    # Encrypted Token Storage
    auth_token: Optional[AuthToken]   # Encrypted
    
    # Cached Data
    buying_power: float
    nav: float                        # Net Asset Value
    total_market_value: float
    cash_balance: float
    
    # Metadata
    created_at: datetime
    updated_at: datetime
```

### 4.2. Auth Token

```python
@dataclass
class AuthToken:
    """Broker API authentication token"""
    
    access_token: str                 # Encrypted
    refresh_token: Optional[str]      # Encrypted
    token_type: str = "Bearer"
    expires_at: datetime
    scope: Optional[str]
    
    @property
    def is_expired(self) -> bool:
        return datetime.utcnow() >= self.expires_at
    
    @property
    def needs_refresh(self) -> bool:
        # Refresh 5 minutes before expiry
        buffer = timedelta(minutes=5)
        return datetime.utcnow() >= (self.expires_at - buffer)
```

### 4.3. Portfolio Position

```python
@dataclass
class PortfolioPosition:
    """A single position in portfolio"""
    
    symbol: str                       # Stock symbol (e.g., VNM)
    quantity: int                     # Number of shares
    avg_cost: float                   # Average cost per share
    current_price: float              # Current market price
    market_value: float               # quantity * current_price
    unrealized_pnl: float             # Profit/Loss
    unrealized_pnl_percent: float     # P&L %
    
    # Additional info
    sellable_quantity: int            # T+2 available
    locked_quantity: int              # In pending orders
    
    @property
    def total_cost(self) -> float:
        return self.avg_cost * self.quantity
```

### 4.4. Stock Quote

```python
@dataclass
class StockQuote:
    """Real-time stock quote"""
    
    symbol: str
    exchange: str                     # HOSE, HNX, UPCOM
    
    # Prices
    price: float                      # Current/Last price
    open: float                       # Opening price
    high: float                       # Day high
    low: float                        # Day low
    close: float                      # Previous close
    
    # Changes
    change: float                     # Price change
    change_percent: float             # % change
    
    # Volume
    volume: int                       # Shares traded
    value: float                      # Trading value
    
    # Reference
    ceiling: float                    # Price ceiling (+7%)
    floor: float                      # Price floor (-7%)
    ref: float                        # Reference price
    
    # Order book (simplified)
    bid_price: float
    bid_volume: int
    ask_price: float
    ask_volume: int
    
    timestamp: datetime
```

### 4.5. Order Request

```python
@dataclass
class OrderRequest:
    """Request to place an order"""
    
    account_id: str                   # BrokerAccount ID
    symbol: str
    side: OrderSide                   # BUY, SELL
    quantity: int
    order_type: OrderType             # LIMIT, MARKET, ATO, ATC
    price: Optional[float]            # Required for LIMIT
    
    # Optional
    time_in_force: str = "DAY"        # DAY, GTC (Good Till Cancel)
    note: Optional[str] = None
    
    def validate(self) -> List[str]:
        errors = []
        if self.quantity <= 0:
            errors.append("Quantity must be positive")
        if self.quantity % 100 != 0:
            errors.append("Quantity must be multiple of 100")
        if self.order_type == OrderType.LIMIT and not self.price:
            errors.append("Price required for LIMIT orders")
        return errors
```

### 4.6. Order Result

```python
@dataclass
class OrderResult:
    """Result from broker after placing order"""
    
    order_id: str                     # Broker's order ID
    account_id: str                   # Our BrokerAccount ID
    symbol: str
    side: OrderSide
    quantity: int
    price: Optional[float]
    order_type: OrderType
    
    status: OrderStatus               # PENDING, FILLED, etc.
    filled_quantity: int = 0
    filled_price: Optional[float] = None
    
    # Status tracking
    submitted_at: datetime
    updated_at: datetime
    filled_at: Optional[datetime]
    cancelled_at: Optional[datetime]
    
    # Error info
    error_code: Optional[str]
    error_message: Optional[str]
```

### 4.7. Enums

```python
class BrokerType(str, Enum):
    TCBS = "TCBS"
    SSI = "SSI"
    VNDIRECT = "VNDIRECT"
    MOCK = "MOCK"

class BrokerConnectionStatus(str, Enum):
    CONNECTED = "CONNECTED"
    DISCONNECTED = "DISCONNECTED"
    TOKEN_EXPIRED = "TOKEN_EXPIRED"
    ERROR = "ERROR"

class OrderSide(str, Enum):
    BUY = "BUY"
    SELL = "SELL"

class OrderType(str, Enum):
    LIMIT = "LIMIT"
    MARKET = "MARKET"
    ATO = "ATO"           # At The Open
    ATC = "ATC"           # At The Close

class OrderStatus(str, Enum):
    PENDING = "PENDING"           # Created, not sent
    SUBMITTED = "SUBMITTED"       # Sent to broker
    PARTIAL_FILLED = "PARTIAL_FILLED"
    FILLED = "FILLED"
    REJECTED = "REJECTED"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"
```

---

## 5. API SPECIFICATIONS

### 5.1. GET /api/v1/brokers/supported

**Lấy danh sách brokers được hỗ trợ**

**Request:**
```http
GET /api/v1/brokers/supported
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "brokers": [
      {
        "code": "TCBS",
        "name": "Techcombank Securities",
        "logo_url": "https://cdn.../tcbs.png",
        "status": "AVAILABLE",
        "features": ["TRADING", "PORTFOLIO", "MARKET_DATA"],
        "oauth_url": "https://api.tcbs.com.vn/oauth/authorize"
      },
      {
        "code": "MOCK",
        "name": "Demo Broker",
        "logo_url": "https://cdn.../mock.png",
        "status": "AVAILABLE",
        "features": ["TRADING", "PORTFOLIO", "MARKET_DATA"],
        "oauth_url": null
      }
    ]
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.2. POST /api/v1/brokers/connect/init

**Khởi tạo kết nối broker (bước 1)**

**Request:**
```http
POST /api/v1/brokers/connect/init
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "broker_type": "TCBS",
  "redirect_uri": "smartvest://broker/callback"
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "oauth_url": "https://api.tcbs.com.vn/oauth/authorize?client_id=xxx&redirect_uri=xxx&state=xxx",
    "state": "random-state-string",
    "expires_in": 600
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.3. POST /api/v1/brokers/connect/callback

**Hoàn tất kết nối broker (bước 2)**

**Request:**
```http
POST /api/v1/brokers/connect/callback
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "broker_type": "TCBS",
  "code": "authorization-code-from-broker",
  "state": "random-state-string"
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "account": {
      "id": "broker-account-uuid",
      "broker_type": "TCBS",
      "broker_account_id": "123456789",
      "broker_account_name": "NGUYEN VAN A",
      "status": "CONNECTED",
      "buying_power": 50000000,
      "nav": 150000000,
      "created_at": "2025-12-22T10:00:00Z"
    }
  },
  "message": "Broker connected successfully",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.4. POST /api/v1/brokers/{user_id}/connect (Mock/Simple)

**Kết nối Mock broker (development)**

**Request:**
```http
POST /api/v1/brokers/user-uuid/connect
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "broker_type": "MOCK",
  "broker_account_id": "MOCK-123456",
  "credentials": {
    "username": "demo_user",
    "password": "demo_pass"
  }
}
```

**Response - Success (201):**
```json
{
  "success": true,
  "data": {
    "id": "broker-account-uuid",
    "user_id": "user-uuid",
    "broker_type": "MOCK",
    "broker_account_id": "MOCK-123456",
    "broker_account_name": "Demo Account",
    "status": "CONNECTED",
    "buying_power": 100000000,
    "nav": 100000000,
    "positions": []
  },
  "message": "Broker connected",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.5. POST /api/v1/brokers/{account_id}/disconnect

**Ngắt kết nối broker**

**Request:**
```http
POST /api/v1/brokers/broker-account-uuid/disconnect
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "message": "Broker disconnected",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

**Error (400):**
```json
{
  "success": false,
  "error": {
    "code": "ERR_PENDING_ORDERS",
    "message": "Cannot disconnect: 2 pending orders exist",
    "details": {
      "pending_orders": ["order-1", "order-2"]
    }
  }
}
```

---

### 5.6. GET /api/v1/brokers/user/{user_id}

**Lấy danh sách broker accounts của user**

**Request:**
```http
GET /api/v1/brokers/user/user-uuid
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "accounts": [
      {
        "id": "account-uuid-1",
        "broker_type": "TCBS",
        "broker_account_id": "123456789",
        "broker_account_name": "NGUYEN VAN A",
        "status": "CONNECTED",
        "buying_power": 50000000,
        "nav": 150000000,
        "total_market_value": 100000000,
        "last_sync_at": "2025-12-22T10:00:00Z"
      },
      {
        "id": "account-uuid-2",
        "broker_type": "SSI",
        "broker_account_id": "987654321",
        "broker_account_name": "NGUYEN VAN A",
        "status": "TOKEN_EXPIRED",
        "buying_power": 0,
        "nav": 0,
        "last_sync_at": "2025-12-20T10:00:00Z",
        "sync_error": "Token expired, please reconnect"
      }
    ],
    "total": 2
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.7. POST /api/v1/brokers/{account_id}/sync

**Sync dữ liệu account từ broker**

**Request:**
```http
POST /api/v1/brokers/account-uuid/sync
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "id": "account-uuid",
    "broker_type": "TCBS",
    "status": "CONNECTED",
    "buying_power": 55000000,
    "nav": 155000000,
    "cash_balance": 55000000,
    "total_market_value": 100000000,
    "positions": [
      {
        "symbol": "VNM",
        "quantity": 500,
        "avg_cost": 75000,
        "current_price": 78000,
        "market_value": 39000000,
        "unrealized_pnl": 1500000,
        "unrealized_pnl_percent": 4.0,
        "sellable_quantity": 500
      },
      {
        "symbol": "HPG",
        "quantity": 1000,
        "avg_cost": 28000,
        "current_price": 30000,
        "market_value": 30000000,
        "unrealized_pnl": 2000000,
        "unrealized_pnl_percent": 7.14,
        "sellable_quantity": 1000
      }
    ],
    "last_sync_at": "2025-12-22T10:05:00Z"
  },
  "message": "Account synced",
  "timestamp": "2025-12-22T10:05:00Z"
}
```

---

### 5.8. GET /api/v1/brokers/{account_id}/buying-power

**Lấy sức mua**

**Request:**
```http
GET /api/v1/brokers/account-uuid/buying-power
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "buying_power": 55000000,
    "cash_balance": 55000000,
    "margin_available": 0,
    "pending_buy_orders": 5000000,
    "available_to_trade": 50000000,
    "currency": "VND",
    "updated_at": "2025-12-22T10:00:00Z"
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.9. GET /api/v1/brokers/{account_id}/portfolio

**Lấy danh mục đầu tư**

**Request:**
```http
GET /api/v1/brokers/account-uuid/portfolio
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "summary": {
      "nav": 155000000,
      "total_market_value": 100000000,
      "cash_balance": 55000000,
      "total_cost": 96500000,
      "total_unrealized_pnl": 3500000,
      "total_unrealized_pnl_percent": 3.63
    },
    "positions": [
      {
        "symbol": "VNM",
        "company_name": "Vietnam Dairy Products",
        "quantity": 500,
        "avg_cost": 75000,
        "current_price": 78000,
        "market_value": 39000000,
        "weight_percent": 25.16,
        "unrealized_pnl": 1500000,
        "unrealized_pnl_percent": 4.0,
        "sellable_quantity": 500,
        "locked_quantity": 0
      },
      {
        "symbol": "HPG",
        "company_name": "Hoa Phat Group",
        "quantity": 1000,
        "avg_cost": 28000,
        "current_price": 30000,
        "market_value": 30000000,
        "weight_percent": 19.35,
        "unrealized_pnl": 2000000,
        "unrealized_pnl_percent": 7.14,
        "sellable_quantity": 1000,
        "locked_quantity": 0
      }
    ]
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.10. GET /api/v1/brokers/quotes/{symbol}

**Lấy giá cổ phiếu**

**Request:**
```http
GET /api/v1/brokers/quotes/VNM
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "symbol": "VNM",
    "exchange": "HOSE",
    "company_name": "Vietnam Dairy Products",
    "price": 78000,
    "open": 77500,
    "high": 78500,
    "low": 77000,
    "close": 77200,
    "change": 800,
    "change_percent": 1.04,
    "volume": 1250000,
    "value": 97500000000,
    "ceiling": 82500,
    "floor": 71900,
    "ref": 77200,
    "bid_price": 77900,
    "bid_volume": 15000,
    "ask_price": 78000,
    "ask_volume": 8000,
    "timestamp": "2025-12-22T10:30:00Z"
  },
  "timestamp": "2025-12-22T10:30:00Z"
}
```

---

### 5.11. POST /api/v1/brokers/quotes/batch

**Lấy giá nhiều cổ phiếu**

**Request:**
```http
POST /api/v1/brokers/quotes/batch
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "symbols": ["VNM", "HPG", "VIC", "VHM"]
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "quotes": [
      {
        "symbol": "VNM",
        "price": 78000,
        "change": 800,
        "change_percent": 1.04,
        ...
      },
      {
        "symbol": "HPG",
        "price": 30000,
        "change": 500,
        "change_percent": 1.69,
        ...
      }
    ]
  },
  "timestamp": "2025-12-22T10:30:00Z"
}
```

---

### 5.12. POST /api/v1/brokers/{account_id}/orders

**Đặt lệnh**

**Request:**
```http
POST /api/v1/brokers/account-uuid/orders
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "symbol": "VNM",
  "side": "BUY",
  "quantity": 100,
  "order_type": "LIMIT",
  "price": 78000,
  "note": "Buy VNM for portfolio"
}
```

**Request Schema:**
| Field | Type | Required | Validation |
|-------|------|----------|------------|
| symbol | string | Yes | Valid stock symbol |
| side | enum | Yes | BUY, SELL |
| quantity | int | Yes | > 0, multiple of 100 |
| order_type | enum | Yes | LIMIT, MARKET, ATO, ATC |
| price | float | Conditional | Required for LIMIT |
| note | string | No | Max 200 chars |

**Response - Success (201):**
```json
{
  "success": true,
  "data": {
    "order_id": "order-uuid",
    "broker_order_id": "BRK-123456",
    "account_id": "account-uuid",
    "symbol": "VNM",
    "side": "BUY",
    "quantity": 100,
    "price": 78000,
    "order_type": "LIMIT",
    "status": "SUBMITTED",
    "filled_quantity": 0,
    "submitted_at": "2025-12-22T10:30:00Z"
  },
  "message": "Order placed successfully",
  "timestamp": "2025-12-22T10:30:00Z"
}
```

**Error Codes:**
| Code | HTTP Status | Description |
|------|-------------|-------------|
| ERR_INSUFFICIENT_BUYING_POWER | 400 | Không đủ sức mua |
| ERR_INSUFFICIENT_QUANTITY | 400 | Không đủ số lượng để bán |
| ERR_INVALID_QUANTITY | 400 | Số lượng phải là bội của 100 |
| ERR_INVALID_PRICE | 400 | Giá không trong range ceiling/floor |
| ERR_MARKET_CLOSED | 400 | Thị trường đã đóng |
| ERR_SYMBOL_SUSPENDED | 400 | Mã CK bị tạm ngưng |

---

### 5.13. GET /api/v1/brokers/{account_id}/orders

**Lấy danh sách lệnh**

**Request:**
```http
GET /api/v1/brokers/account-uuid/orders?status=PENDING&limit=20
Authorization: Bearer {access_token}
```

**Query Parameters:**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| status | enum | all | Filter by status |
| symbol | string | all | Filter by symbol |
| from_date | date | 7 days ago | Start date |
| to_date | date | today | End date |
| limit | int | 20 | Max results |
| cursor | string | null | Pagination |

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "orders": [
      {
        "order_id": "order-uuid-1",
        "broker_order_id": "BRK-123456",
        "symbol": "VNM",
        "side": "BUY",
        "quantity": 100,
        "filled_quantity": 0,
        "price": 78000,
        "order_type": "LIMIT",
        "status": "SUBMITTED",
        "submitted_at": "2025-12-22T10:30:00Z"
      },
      {
        "order_id": "order-uuid-2",
        "broker_order_id": "BRK-123455",
        "symbol": "HPG",
        "side": "BUY",
        "quantity": 200,
        "filled_quantity": 200,
        "price": 30000,
        "filled_price": 29900,
        "order_type": "LIMIT",
        "status": "FILLED",
        "submitted_at": "2025-12-22T09:15:00Z",
        "filled_at": "2025-12-22T09:17:00Z"
      }
    ],
    "total": 15,
    "next_cursor": "cursor-xxx"
  },
  "timestamp": "2025-12-22T10:30:00Z"
}
```

---

### 5.14. GET /api/v1/brokers/{account_id}/orders/{order_id}

**Lấy chi tiết lệnh**

**Request:**
```http
GET /api/v1/brokers/account-uuid/orders/order-uuid
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "order_id": "order-uuid",
    "broker_order_id": "BRK-123456",
    "account_id": "account-uuid",
    "symbol": "VNM",
    "company_name": "Vietnam Dairy Products",
    "side": "BUY",
    "quantity": 100,
    "filled_quantity": 50,
    "remaining_quantity": 50,
    "price": 78000,
    "filled_price": 77900,
    "order_type": "LIMIT",
    "status": "PARTIAL_FILLED",
    "estimated_value": 7800000,
    "filled_value": 3895000,
    "submitted_at": "2025-12-22T10:30:00Z",
    "updated_at": "2025-12-22T10:35:00Z",
    "fills": [
      {
        "fill_id": "fill-1",
        "quantity": 50,
        "price": 77900,
        "filled_at": "2025-12-22T10:35:00Z"
      }
    ]
  },
  "timestamp": "2025-12-22T10:35:00Z"
}
```

---

### 5.15. DELETE /api/v1/brokers/{account_id}/orders/{order_id}

**Hủy lệnh**

**Request:**
```http
DELETE /api/v1/brokers/account-uuid/orders/order-uuid
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "order_id": "order-uuid",
    "status": "CANCELLED",
    "cancelled_at": "2025-12-22T10:40:00Z"
  },
  "message": "Order cancelled",
  "timestamp": "2025-12-22T10:40:00Z"
}
```

**Error Codes:**
| Code | HTTP Status | Description |
|------|-------------|-------------|
| ERR_ORDER_NOT_FOUND | 404 | Lệnh không tồn tại |
| ERR_ORDER_FILLED | 400 | Lệnh đã khớp hoàn toàn |
| ERR_ORDER_CANCELLED | 400 | Lệnh đã bị hủy |
| ERR_CANCEL_FAILED | 400 | Broker từ chối hủy |

---

## 6. BROKER ADAPTER INTERFACE

### 6.1. Core Interfaces

```python
from abc import ABC, abstractmethod
from typing import List, Optional

class IBrokerAuthenticator(ABC):
    """Handle broker authentication"""
    
    @abstractmethod
    async def get_oauth_url(self, redirect_uri: str, state: str) -> str:
        """Generate OAuth URL for user login"""
        pass
    
    @abstractmethod
    async def exchange_code(self, code: str, redirect_uri: str) -> AuthToken:
        """Exchange auth code for tokens"""
        pass
    
    @abstractmethod
    async def refresh_token(self, refresh_token: str) -> AuthToken:
        """Refresh access token"""
        pass
    
    @abstractmethod
    async def revoke_token(self, token: str) -> bool:
        """Revoke token"""
        pass


class IBrokerAccountReader(ABC):
    """Read broker account data"""
    
    @abstractmethod
    async def get_account_info(self, token: AuthToken) -> dict:
        """Get account information"""
        pass
    
    @abstractmethod
    async def get_buying_power(self, token: AuthToken) -> float:
        """Get available buying power"""
        pass
    
    @abstractmethod
    async def get_portfolio(self, token: AuthToken) -> List[PortfolioPosition]:
        """Get portfolio positions"""
        pass


class IBrokerOrderExecutor(ABC):
    """Execute orders at broker"""
    
    @abstractmethod
    async def place_order(self, token: AuthToken, request: OrderRequest) -> OrderResult:
        """Place a new order"""
        pass
    
    @abstractmethod
    async def cancel_order(self, token: AuthToken, order_id: str) -> bool:
        """Cancel an order"""
        pass
    
    @abstractmethod
    async def get_order_status(self, token: AuthToken, order_id: str) -> OrderResult:
        """Get order status"""
        pass
    
    @abstractmethod
    async def get_orders(self, token: AuthToken, filters: dict) -> List[OrderResult]:
        """Get order history"""
        pass


class IBrokerMarketData(ABC):
    """Get market data"""
    
    @abstractmethod
    async def get_quote(self, symbol: str) -> StockQuote:
        """Get single stock quote"""
        pass
    
    @abstractmethod
    async def get_quotes(self, symbols: List[str]) -> List[StockQuote]:
        """Get multiple quotes"""
        pass
    
    @abstractmethod
    async def get_order_book(self, symbol: str) -> dict:
        """Get order book"""
        pass
```

### 6.2. Mock Adapter Implementation

```python
class MockBrokerAdapter(
    IBrokerAuthenticator,
    IBrokerAccountReader,
    IBrokerOrderExecutor,
    IBrokerMarketData
):
    """Mock broker for development and testing"""
    
    def __init__(self):
        self._accounts = {}  # Mock account data
        self._orders = {}    # Mock orders
        self._prices = {}    # Mock prices
    
    async def get_oauth_url(self, redirect_uri: str, state: str) -> str:
        # Mock returns direct success
        return f"{redirect_uri}?code=mock-code&state={state}"
    
    async def exchange_code(self, code: str, redirect_uri: str) -> AuthToken:
        return AuthToken(
            access_token="mock-access-token",
            refresh_token="mock-refresh-token",
            expires_at=datetime.utcnow() + timedelta(hours=1)
        )
    
    async def get_buying_power(self, token: AuthToken) -> float:
        # Return random buying power for demo
        return 100_000_000.0
    
    async def get_portfolio(self, token: AuthToken) -> List[PortfolioPosition]:
        # Return demo positions
        return [
            PortfolioPosition(
                symbol="VNM",
                quantity=500,
                avg_cost=75000,
                current_price=78000,
                market_value=39000000,
                unrealized_pnl=1500000,
                unrealized_pnl_percent=4.0
            ),
            ...
        ]
    
    async def place_order(self, token: AuthToken, request: OrderRequest) -> OrderResult:
        order_id = str(uuid4())
        # Simulate order execution with random delay
        await asyncio.sleep(random.uniform(0.1, 0.3))
        
        return OrderResult(
            order_id=order_id,
            account_id=request.account_id,
            symbol=request.symbol,
            side=request.side,
            quantity=request.quantity,
            price=request.price,
            order_type=request.order_type,
            status=OrderStatus.SUBMITTED,
            submitted_at=datetime.utcnow()
        )
```

---

## 7. WORKFLOWS

### 7.1. Broker Connection Flow (OAuth)

```
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│  User   │───►│ Select      │───►│ POST /init  │───►│ Generate      │
│         │    │ Broker      │    │             │    │ OAuth URL     │
└─────────┘    └─────────────┘    └─────────────┘    └───────────────┘
                                                              │
                                                              ▼
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│  User   │───►│ Login at    │───►│ Authorize   │───►│ Redirect      │
│         │    │ Broker Page │    │ SmartVest   │    │ with Code     │
└─────────┘    └─────────────┘    └─────────────┘    └───────────────┘
                                                              │
                                                              ▼
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│ Account │◄───│ Sync Data   │◄───│ Store Token │◄───│ POST /callback│
│ Linked  │    │             │    │ (Encrypted) │    │ Exchange Code │
└─────────┘    └─────────────┘    └─────────────┘    └───────────────┘
```

### 7.2. Order Placement Flow

```
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│  User   │───►│ Submit      │───►│ Validate    │───►│ Check Buying  │
│         │    │ Order       │    │ Request     │    │ Power/Qty     │
└─────────┘    └─────────────┘    └─────────────┘    └───────────────┘
                                                              │
                                         ┌────────────────────┼────────────────────┐
                                         │ Insufficient       │ Sufficient
                                         ▼                    ▼
                                   ┌───────────┐       ┌───────────────┐
                                   │ Return    │       │ Submit to     │
                                   │ Error     │       │ Broker API    │
                                   └───────────┘       └───────────────┘
                                                              │
                                                              ▼
                                                       ┌───────────────┐
                                                       │ Track Status  │
                                                       │ Notify User   │
                                                       └───────────────┘
```

### 7.3. Token Refresh Flow (Background)

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│  Scheduler  │───►│ Check Token │───►│ Token Near  │───►│ Refresh Token │
│  (Every 5m) │    │ Expiry      │    │ Expiry?     │    │ via API       │
└─────────────┘    └─────────────┘    └─────────────┘    └───────────────┘
                                         │ No                    │
                                         ▼                       ▼
                                   ┌───────────┐          ┌───────────────┐
                                   │ Skip      │          │ Store New     │
                                   │           │          │ Token         │
                                   └───────────┘          └───────────────┘
                                                                 │ Failed
                                                                 ▼
                                                          ┌───────────────┐
                                                          │ Mark Account  │
                                                          │ TOKEN_EXPIRED │
                                                          │ Notify User   │
                                                          └───────────────┘
```

---

## 8. BUSINESS RULES

### 8.1. Connection Rules

| Rule ID | Description |
|---------|-------------|
| BR-BRK-001 | User có thể kết nối nhiều broker accounts |
| BR-BRK-002 | Mỗi broker account chỉ kết nối với 1 SmartVest account |
| BR-BRK-003 | Token phải được encrypt before storage |
| BR-BRK-004 | Auto refresh token 5 minutes before expiry |
| BR-BRK-005 | Notify user nếu token refresh failed |

### 8.2. Trading Rules

| Rule ID | Description |
|---------|-------------|
| BR-BRK-010 | Order quantity phải là bội của 100 |
| BR-BRK-011 | LIMIT price phải trong range floor-ceiling |
| BR-BRK-012 | Check buying power trước khi BUY |
| BR-BRK-013 | Check sellable quantity trước khi SELL |
| BR-BRK-014 | Trading chỉ được trong giờ giao dịch |

### 8.3. Trading Hours

| Exchange | Session | Time |
|----------|---------|------|
| HOSE/HNX | ATO | 09:00 - 09:15 |
| HOSE/HNX | Continuous 1 | 09:15 - 11:30 |
| HOSE/HNX | Lunch Break | 11:30 - 13:00 |
| HOSE/HNX | Continuous 2 | 13:00 - 14:30 |
| HOSE/HNX | ATC | 14:30 - 14:45 |
| UPCOM | Continuous | 09:00 - 15:00 |

### 8.4. Price Constraints

| Rule | HOSE | HNX | UPCOM |
|------|------|-----|-------|
| Ceiling | Ref + 7% | Ref + 10% | Ref + 15% |
| Floor | Ref - 7% | Ref - 10% | Ref - 15% |
| Tick Size | Varies by price | Varies | 100 VND |

---

## 9. ERROR HANDLING

### 9.1. Error Codes

| Code | HTTP | Description |
|------|------|-------------|
| ERR_BROKER_NOT_SUPPORTED | 400 | Broker không được hỗ trợ |
| ERR_OAUTH_FAILED | 400 | OAuth authentication failed |
| ERR_TOKEN_EXPIRED | 401 | Broker token expired |
| ERR_BROKER_DISCONNECTED | 400 | Broker account disconnected |
| ERR_SYNC_FAILED | 500 | Failed to sync with broker |
| ERR_INSUFFICIENT_BUYING_POWER | 400 | Không đủ sức mua |
| ERR_INSUFFICIENT_QUANTITY | 400 | Không đủ số lượng để bán |
| ERR_INVALID_QUANTITY | 400 | Số lượng không hợp lệ |
| ERR_INVALID_PRICE | 400 | Giá không hợp lệ |
| ERR_MARKET_CLOSED | 400 | Thị trường đã đóng |
| ERR_SYMBOL_SUSPENDED | 400 | Mã CK bị tạm ngưng |
| ERR_ORDER_NOT_FOUND | 404 | Lệnh không tồn tại |
| ERR_CANCEL_FAILED | 400 | Không thể hủy lệnh |
| ERR_BROKER_API_ERROR | 502 | Broker API error |
| ERR_BROKER_TIMEOUT | 504 | Broker API timeout |

### 9.2. Retry Strategy

```python
RETRY_CONFIG = {
    "max_retries": 3,
    "backoff_factor": 0.5,  # seconds
    "retry_on": [
        "ERR_BROKER_TIMEOUT",
        "ERR_BROKER_API_ERROR"
    ],
    "no_retry_on": [
        "ERR_INSUFFICIENT_BUYING_POWER",
        "ERR_INVALID_PRICE",
        "ERR_TOKEN_EXPIRED"
    ]
}
```

---

## 10. TEST CASES

### 10.1. Connection Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-BRK-C001 | Connect MOCK broker | 201, Account linked |
| TC-BRK-C002 | Connect with invalid credentials | 401, Error |
| TC-BRK-C003 | Disconnect clean account | 200, Disconnected |
| TC-BRK-C004 | Disconnect with pending orders | 400, Blocked |
| TC-BRK-C005 | Reconnect after disconnect | 201, Reconnected |

### 10.2. Order Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-BRK-O001 | Place valid LIMIT BUY | 201, Submitted |
| TC-BRK-O002 | Place with insufficient funds | 400, Error |
| TC-BRK-O003 | Place invalid quantity (150) | 400, Error |
| TC-BRK-O004 | Cancel pending order | 200, Cancelled |
| TC-BRK-O005 | Cancel filled order | 400, Error |

---

## 11. SECURITY REQUIREMENTS

### 11.1. Token Storage
- All tokens encrypted with AES-256
- Encryption key stored in secure vault
- Token never logged
- Token transmitted only over HTTPS

### 11.2. API Security
- All broker API calls via server-side
- Never expose broker tokens to client
- Validate all requests before forwarding

### 11.3. Audit Trail
- Log all broker connections/disconnections
- Log all order operations
- Store logs for 7 years (regulatory)

---

*Document Version: 1.0 | Last Updated: 2025-12-22 | Status: Draft*
