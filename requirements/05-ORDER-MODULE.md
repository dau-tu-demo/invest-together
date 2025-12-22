# MODULE 05: ORDER MANAGEMENT

| **Module** | Order Management |
| :--- | :--- |
| **Version** | 1.0 |
| **Status** | Draft |
| **Priority** | P0 - Critical |
| **Owner** | Backend Team |

---

## 📋 MỤC LỤC

1. [Tổng quan Module](#1-tổng-quan-module)
2. [Order Types](#2-order-types)
3. [Use Cases](#3-use-cases)
4. [Data Models](#4-data-models)
5. [API Specifications](#5-api-specifications)
6. [Smart Allocation](#6-smart-allocation)
7. [Execution Engine](#7-execution-engine)
8. [Workflows](#8-workflows)
9. [Business Rules](#9-business-rules)
10. [Error Handling](#10-error-handling)
11. [Test Cases](#11-test-cases)

---

## 1. TỔNG QUAN MODULE

### 1.1. Mục đích
Module Order Management xử lý tất cả các loại lệnh giao dịch:
- Lệnh cá nhân (Individual Orders)
- Lệnh nhóm (Group Orders)
- Lệnh đề xuất từ child (Parent Approval Orders)
- Phân bổ thông minh (Smart Allocation)
- Thực thi song song (Parallel Execution)

### 1.2. Order Flow Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        ORDER SOURCES                                 │
├─────────────────┬─────────────────┬─────────────────────────────────┤
│   Individual    │   Group Order   │   Child Request                 │
│   Order         │   (Proposal)    │   (Parent Approval)             │
└────────┬────────┴────────┬────────┴──────────────┬──────────────────┘
         │                 │                       │
         ▼                 ▼                       ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     VALIDATION LAYER                                 │
│  • Symbol validation    • Price validation     • Quantity check     │
│  • Buying power check   • Sell quantity check  • Limit checks       │
└─────────────────────────────────────────────────────────────────────┘
         │                 │                       │
         │                 ▼                       │
         │    ┌────────────────────────┐          │
         │    │   VOTING (if group)    │          │
         │    │   • UNANIMOUS          │          │
         │    │   • MAJORITY           │          │
         │    │   • FOLLOW_LEADER      │          │
         │    └───────────┬────────────┘          │
         │                │                       │
         │                ▼                       │
         │    ┌────────────────────────┐          │
         │    │   SMART ALLOCATION     │          │
         │    │   Calculate per member │          │
         │    └───────────┬────────────┘          │
         │                │                       │
         ▼                ▼                       ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      EXECUTION ENGINE                                │
│  • Parallel submission    • < 500ms spread    • Retry logic         │
└─────────────────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     POST-EXECUTION                                   │
│  • Status tracking     • Ledger update    • Notifications           │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 2. ORDER TYPES

### 2.1. By Execution Type

| Type | Description | Price Required |
|------|-------------|----------------|
| **LIMIT** | Lệnh giới hạn - khớp tại giá đặt hoặc tốt hơn | Yes |
| **MARKET** | Lệnh thị trường - khớp tại giá hiện tại | No |
| **ATO** | At The Open - khớp giá mở cửa (9:00-9:15) | No |
| **ATC** | At The Close - khớp giá đóng cửa (14:30-14:45) | No |

### 2.2. By Source

| Source | Description | Approval |
|--------|-------------|----------|
| **INDIVIDUAL** | Lệnh từ user's own account | None |
| **GROUP** | Lệnh từ group proposal | Voting |
| **CHILD_REQUEST** | Lệnh đề xuất từ child | Parent approval |
| **COPY_TRADE** | Lệnh copy từ leader (future) | Auto/Veto |

### 2.3. By Side

| Side | Description | Check |
|------|-------------|-------|
| **BUY** | Mua cổ phiếu | Buying power |
| **SELL** | Bán cổ phiếu | Sellable quantity |

---

## 3. USE CASES

### UC-ORD-001: Đặt lệnh cá nhân

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-ORD-001 |
| **Name** | Place Individual Order |
| **Actor** | User |
| **Priority** | P0 |
| **Precondition** | Broker connected, sufficient funds/shares |
| **Postcondition** | Order submitted to broker |

**Main Flow:**
1. User select symbol
2. User enter order details (side, qty, type, price)
3. System validate order
4. System check buying power (BUY) or sellable qty (SELL)
5. System submit to broker
6. System return order confirmation
7. System track status until filled/cancelled

---

### UC-ORD-002: Tạo Group Order Proposal

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-ORD-002 |
| **Name** | Create Group Order Proposal |
| **Actor** | Group Member (with permission) |
| **Priority** | P0 |
| **Precondition** | Group exists, user has propose permission |
| **Postcondition** | Proposal created, voting started |

**Main Flow:**
1. User select group
2. User enter order details
3. System calculate allocations based on method
4. System validate all members have sufficient funds
5. System create proposal
6. System notify members for voting
7. System wait for voting result

---

### UC-ORD-003: Execute Group Order

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-ORD-003 |
| **Name** | Execute Approved Group Order |
| **Actor** | System |
| **Priority** | P0 |
| **Precondition** | Proposal approved |
| **Postcondition** | Orders placed at all members' brokers |

**Main Flow:**
1. Voting concludes → Approved
2. System filter participating members
3. System recalculate final allocations
4. System prepare orders for each broker
5. System submit orders in parallel
6. System track all order statuses
7. System update virtual ledger on fills
8. System notify members of results

---

### UC-ORD-004: Child Order Request

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-ORD-004 |
| **Name** | Child Request Order |
| **Actor** | Child |
| **Priority** | P0 |
| **Precondition** | Child in FAMILY group, within limits |
| **Postcondition** | Request sent to parent |

**Main Flow:**
1. Child select symbol (from allowed list)
2. Child enter amount (within limits)
3. System validate against child limits
4. System check blacklist
5. System send request to parent
6. Parent receives notification
7. Parent reviews with AI risk assessment
8. Parent approves/rejects
9. If approved, execute on parent's broker

---

### UC-ORD-005: Cancel Order

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-ORD-005 |
| **Name** | Cancel Pending Order |
| **Actor** | User |
| **Priority** | P0 |
| **Precondition** | Order PENDING or PARTIAL_FILLED |
| **Postcondition** | Order cancelled |

---

### UC-ORD-006: View Order History

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-ORD-006 |
| **Name** | View Order History |
| **Actor** | User |
| **Priority** | P0 |
| **Precondition** | None |
| **Postcondition** | Order history displayed |

---

### UC-ORD-007: Retry Failed Order

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-ORD-007 |
| **Name** | Retry Failed Order |
| **Actor** | User/System |
| **Priority** | P1 |
| **Precondition** | Order failed with retryable error |
| **Postcondition** | Order resubmitted |

---

## 4. DATA MODELS

### 4.1. Order Entity

```python
class Order(AggregateRoot):
    """Order aggregate root"""
    
    id: str                           # SmartVest Order ID (UUID)
    broker_order_id: Optional[str]    # Broker's order ID
    
    # Source
    source_type: OrderSourceType      # INDIVIDUAL, GROUP, CHILD_REQUEST
    source_id: Optional[str]          # Proposal ID or Request ID
    
    # User & Account
    user_id: str
    broker_account_id: str
    
    # Order Details
    symbol: str
    side: OrderSide                   # BUY, SELL
    order_type: OrderType             # LIMIT, MARKET, ATO, ATC
    quantity: int
    price: Optional[float]            # Required for LIMIT
    
    # Status
    status: OrderStatus
    filled_quantity: int = 0
    filled_price: Optional[float]
    
    # Timing
    created_at: datetime
    submitted_at: Optional[datetime]
    filled_at: Optional[datetime]
    cancelled_at: Optional[datetime]
    
    # Group Order specific
    group_id: Optional[str]
    allocation_percent: Optional[float]
    
    # Error handling
    error_code: Optional[str]
    error_message: Optional[str]
    retry_count: int = 0
    
    # Ledger
    ledger_entry_id: Optional[str]    # After filled
```

### 4.2. Order Fill

```python
@dataclass
class OrderFill:
    """Individual fill for partial orders"""
    
    id: str
    order_id: str
    quantity: int
    price: float
    fee: float
    tax: float
    filled_at: datetime
```

### 4.3. Child Order Request

```python
@dataclass
class ChildOrderRequest:
    """Request from child for parent approval"""
    
    id: str
    child_id: str
    parent_id: str
    group_id: str                     # FAMILY group
    
    # Order Details
    symbol: str
    side: OrderSide
    quantity: int
    price: Optional[float]
    amount: float
    
    # AI Assessment
    ai_risk_score: float              # 0-100
    ai_recommendation: str            # APPROVE, CAUTION, REJECT
    ai_reasoning: str
    
    # Status
    status: RequestStatus             # PENDING, APPROVED, REJECTED
    parent_comment: Optional[str]
    
    # Timing
    created_at: datetime
    responded_at: Optional[datetime]
    expires_at: datetime              # Auto-reject after 24h
    
    # If approved
    order_id: Optional[str]           # Created order
```

### 4.4. Group Order Execution

```python
@dataclass
class GroupOrderExecution:
    """Tracks execution of a group order"""
    
    id: str
    proposal_id: str
    group_id: str
    
    # Allocations
    allocations: List[MemberAllocation]
    
    # Summary
    total_orders: int
    successful_orders: int
    failed_orders: int
    
    # Status
    status: ExecutionStatus           # EXECUTING, COMPLETED, PARTIAL, FAILED
    
    # Timing
    started_at: datetime
    completed_at: Optional[datetime]
    execution_time_ms: int            # Total time
    max_spread_ms: int                # Spread between first and last order
```

### 4.5. Member Allocation

```python
@dataclass
class MemberAllocation:
    """Single member's allocation in group order"""
    
    user_id: str
    user_name: str
    broker_account_id: str
    broker_type: BrokerType
    
    # Allocation
    percent: float
    amount: float
    quantity: int
    
    # Order
    order_id: Optional[str]
    order_status: OrderStatus
    filled_quantity: int = 0
    filled_price: Optional[float]
    
    # Error
    error: Optional[str]
```

### 4.6. Enums

```python
class OrderSourceType(str, Enum):
    INDIVIDUAL = "INDIVIDUAL"
    GROUP = "GROUP"
    CHILD_REQUEST = "CHILD_REQUEST"
    COPY_TRADE = "COPY_TRADE"

class OrderStatus(str, Enum):
    PENDING = "PENDING"           # Created, not submitted
    VALIDATING = "VALIDATING"     # Being validated
    SUBMITTED = "SUBMITTED"       # Sent to broker
    PARTIAL_FILLED = "PARTIAL_FILLED"
    FILLED = "FILLED"
    REJECTED = "REJECTED"         # By broker
    CANCELLED = "CANCELLED"       # By user
    EXPIRED = "EXPIRED"
    FAILED = "FAILED"             # System error

class ExecutionStatus(str, Enum):
    EXECUTING = "EXECUTING"
    COMPLETED = "COMPLETED"       # All orders successful
    PARTIAL = "PARTIAL"           # Some failed
    FAILED = "FAILED"             # All failed

class RequestStatus(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"
```

---

## 5. API SPECIFICATIONS

### 5.1. POST /api/v1/orders

**Đặt lệnh cá nhân**

**Request:**
```http
POST /api/v1/orders
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "broker_account_id": "account-uuid",
  "symbol": "VNM",
  "side": "BUY",
  "quantity": 100,
  "order_type": "LIMIT",
  "price": 78000
}
```

**Request Schema:**
| Field | Type | Required | Validation |
|-------|------|----------|------------|
| broker_account_id | string | Yes | Valid linked account |
| symbol | string | Yes | Valid symbol |
| side | enum | Yes | BUY, SELL |
| quantity | int | Yes | > 0, multiple of 100 |
| order_type | enum | Yes | LIMIT, MARKET, ATO, ATC |
| price | float | Conditional | Required for LIMIT |

**Response - Success (201):**
```json
{
  "success": true,
  "data": {
    "id": "order-uuid",
    "broker_order_id": "BRK-123456",
    "symbol": "VNM",
    "side": "BUY",
    "quantity": 100,
    "order_type": "LIMIT",
    "price": 78000,
    "status": "SUBMITTED",
    "estimated_value": 7800000,
    "estimated_fee": 15600,
    "submitted_at": "2025-12-22T10:00:00Z"
  },
  "message": "Order placed successfully",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.2. GET /api/v1/orders

**Lấy danh sách orders**

**Request:**
```http
GET /api/v1/orders?status=PENDING&from_date=2025-12-01&limit=50
Authorization: Bearer {access_token}
```

**Query Parameters:**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| status | enum | all | Filter by status |
| symbol | string | all | Filter by symbol |
| side | enum | all | BUY, SELL |
| source_type | enum | all | INDIVIDUAL, GROUP, etc |
| broker_account_id | string | all | Filter by account |
| from_date | date | 30 days ago | Start date |
| to_date | date | today | End date |
| limit | int | 50 | Max results |
| cursor | string | null | Pagination |

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "orders": [
      {
        "id": "order-uuid-1",
        "broker_order_id": "BRK-123456",
        "symbol": "VNM",
        "company_name": "Vietnam Dairy Products",
        "side": "BUY",
        "quantity": 100,
        "filled_quantity": 100,
        "price": 78000,
        "filled_price": 77900,
        "order_type": "LIMIT",
        "status": "FILLED",
        "source_type": "INDIVIDUAL",
        "value": 7790000,
        "fee": 15580,
        "submitted_at": "2025-12-22T10:00:00Z",
        "filled_at": "2025-12-22T10:05:00Z"
      },
      {
        "id": "order-uuid-2",
        "broker_order_id": "BRK-123457",
        "symbol": "HPG",
        "company_name": "Hoa Phat Group",
        "side": "BUY",
        "quantity": 200,
        "filled_quantity": 100,
        "price": 30000,
        "filled_price": 29900,
        "order_type": "LIMIT",
        "status": "PARTIAL_FILLED",
        "source_type": "GROUP",
        "group_id": "group-uuid",
        "submitted_at": "2025-12-22T09:30:00Z"
      }
    ],
    "total": 25,
    "next_cursor": "cursor-xxx"
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.3. GET /api/v1/orders/{order_id}

**Chi tiết một order**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "id": "order-uuid",
    "broker_order_id": "BRK-123456",
    "broker_account_id": "account-uuid",
    "broker_type": "TCBS",
    "symbol": "VNM",
    "company_name": "Vietnam Dairy Products",
    "side": "BUY",
    "quantity": 100,
    "filled_quantity": 100,
    "remaining_quantity": 0,
    "price": 78000,
    "filled_price": 77900,
    "order_type": "LIMIT",
    "status": "FILLED",
    "source_type": "GROUP",
    "source_id": "proposal-uuid",
    "group_id": "group-uuid",
    "allocation_percent": 25,
    "estimated_value": 7800000,
    "actual_value": 7790000,
    "fee": 15580,
    "tax": 0,
    "net_value": 7805580,
    "fills": [
      {
        "id": "fill-1",
        "quantity": 50,
        "price": 77900,
        "filled_at": "2025-12-22T10:03:00Z"
      },
      {
        "id": "fill-2",
        "quantity": 50,
        "price": 77900,
        "filled_at": "2025-12-22T10:05:00Z"
      }
    ],
    "ledger_entry_id": "ledger-uuid",
    "created_at": "2025-12-22T10:00:00Z",
    "submitted_at": "2025-12-22T10:00:05Z",
    "filled_at": "2025-12-22T10:05:00Z"
  },
  "timestamp": "2025-12-22T10:05:00Z"
}
```

---

### 5.4. DELETE /api/v1/orders/{order_id}

**Hủy lệnh**

**Request:**
```http
DELETE /api/v1/orders/order-uuid
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "id": "order-uuid",
    "status": "CANCELLED",
    "cancelled_quantity": 50,
    "filled_quantity": 50,
    "cancelled_at": "2025-12-22T10:10:00Z"
  },
  "message": "Order cancelled",
  "timestamp": "2025-12-22T10:10:00Z"
}
```

---

### 5.5. POST /api/v1/orders/{order_id}/retry

**Retry failed order**

**Request:**
```http
POST /api/v1/orders/order-uuid/retry
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "id": "order-uuid",
    "status": "SUBMITTED",
    "retry_count": 1,
    "submitted_at": "2025-12-22T10:15:00Z"
  },
  "message": "Order resubmitted",
  "timestamp": "2025-12-22T10:15:00Z"
}
```

---

### 5.6. POST /api/v1/orders/validate

**Validate order before placing**

**Request:**
```http
POST /api/v1/orders/validate
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "broker_account_id": "account-uuid",
  "symbol": "VNM",
  "side": "BUY",
  "quantity": 100,
  "order_type": "LIMIT",
  "price": 78000
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "valid": true,
    "symbol": "VNM",
    "company_name": "Vietnam Dairy Products",
    "current_price": 77800,
    "ceiling": 82500,
    "floor": 71900,
    "estimated_value": 7800000,
    "estimated_fee": 15600,
    "buying_power": 50000000,
    "buying_power_after": 42200000,
    "warnings": []
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

**Response - Invalid (200):**
```json
{
  "success": true,
  "data": {
    "valid": false,
    "errors": [
      {
        "code": "ERR_INSUFFICIENT_BUYING_POWER",
        "message": "Insufficient buying power",
        "details": {
          "required": 7800000,
          "available": 5000000
        }
      }
    ],
    "warnings": [
      {
        "code": "WARN_PRICE_FAR_FROM_MARKET",
        "message": "Price is 5% above market price"
      }
    ]
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.7. POST /api/v1/orders/child-requests

**Child tạo order request**

**Request:**
```http
POST /api/v1/orders/child-requests
Authorization: Bearer {access_token}  # Child's token
Content-Type: application/json

{
  "group_id": "family-group-uuid",
  "symbol": "VNM",
  "side": "BUY",
  "amount": 500000,
  "reason": "I want to buy VNM because milk is good!"
}
```

**Response - Success (201):**
```json
{
  "success": true,
  "data": {
    "id": "request-uuid",
    "child_id": "child-uuid",
    "parent_id": "parent-uuid",
    "symbol": "VNM",
    "company_name": "Vietnam Dairy Products",
    "side": "BUY",
    "amount": 500000,
    "estimated_quantity": 6,
    "status": "PENDING",
    "ai_risk_score": 25,
    "ai_recommendation": "APPROVE",
    "ai_reasoning": "VNM is a stable blue-chip stock suitable for beginners",
    "expires_at": "2025-12-23T10:00:00Z",
    "created_at": "2025-12-22T10:00:00Z"
  },
  "message": "Request sent to parent",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.8. GET /api/v1/orders/child-requests

**Parent xem pending requests**

**Request:**
```http
GET /api/v1/orders/child-requests?status=PENDING
Authorization: Bearer {access_token}  # Parent's token
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "requests": [
      {
        "id": "request-uuid",
        "child_id": "child-uuid",
        "child_name": "Nguyen Van Con",
        "symbol": "VNM",
        "company_name": "Vietnam Dairy Products",
        "side": "BUY",
        "amount": 500000,
        "estimated_quantity": 6,
        "reason": "I want to buy VNM because milk is good!",
        "status": "PENDING",
        "ai_risk_score": 25,
        "ai_recommendation": "APPROVE",
        "ai_reasoning": "VNM is a stable blue-chip stock",
        "child_daily_limit": 1000000,
        "child_today_spent": 200000,
        "expires_at": "2025-12-23T10:00:00Z"
      }
    ],
    "total": 1
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.9. POST /api/v1/orders/child-requests/{request_id}/respond

**Parent approve/reject request**

**Request:**
```http
POST /api/v1/orders/child-requests/request-uuid/respond
Authorization: Bearer {access_token}  # Parent's token
Content-Type: application/json

{
  "approve": true,
  "comment": "Good choice! Remember to diversify.",
  "modify_amount": 400000  # Optional: parent can reduce amount
}
```

**Response - Success (200) - Approved:**
```json
{
  "success": true,
  "data": {
    "request_id": "request-uuid",
    "status": "APPROVED",
    "order": {
      "id": "order-uuid",
      "symbol": "VNM",
      "quantity": 5,
      "status": "SUBMITTED"
    },
    "child_new_balance": 4700000
  },
  "message": "Request approved, order placed",
  "timestamp": "2025-12-22T10:05:00Z"
}
```

---

### 5.10. GET /api/v1/orders/group/{group_id}/executions

**Lấy group order executions**

**Request:**
```http
GET /api/v1/orders/group/group-uuid/executions?limit=20
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "executions": [
      {
        "id": "exec-uuid",
        "proposal_id": "proposal-uuid",
        "symbol": "VNM",
        "side": "BUY",
        "total_amount": 10000000,
        "total_quantity": 128,
        "status": "COMPLETED",
        "successful_orders": 3,
        "failed_orders": 0,
        "execution_time_ms": 350,
        "executed_at": "2025-12-22T10:00:00Z",
        "allocations": [
          {
            "user_name": "Nguyen Van A",
            "quantity": 32,
            "filled_quantity": 32,
            "status": "FILLED"
          },
          {
            "user_name": "Tran Van B",
            "quantity": 32,
            "filled_quantity": 32,
            "status": "FILLED"
          },
          {
            "user_name": "Le Van D",
            "quantity": 64,
            "filled_quantity": 64,
            "status": "FILLED"
          }
        ]
      }
    ],
    "total": 5
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

## 6. SMART ALLOCATION

### 6.1. Allocation Methods

#### EQUAL_AMOUNT
```python
def calculate_equal_amount(total: float, members: List) -> Dict:
    """Each member contributes same VND amount"""
    per_member = total / len(members)
    return {m.user_id: per_member for m in members}

# Example: 10M / 4 members = 2.5M each
```

#### EQUAL_PERCENT
```python
def calculate_equal_percent(percent: float, members: List) -> Dict:
    """Each member contributes same % of their NAV"""
    allocations = {}
    for m in members:
        nav = get_member_nav(m)
        allocations[m.user_id] = nav * percent
    return allocations

# Example: 5% NAV
# Member A (NAV 100M) -> 5M
# Member B (NAV 50M) -> 2.5M
```

#### CUSTOM
```python
def calculate_custom(total: float, members: List, percentages: Dict) -> Dict:
    """Use predefined allocation percentages"""
    return {
        m.user_id: total * percentages[m.user_id]
        for m in members
    }

# Example: A=40%, B=30%, C=30%
# Total 10M -> A: 4M, B: 3M, C: 3M
```

### 6.2. Quantity Rounding

```python
def round_quantity(amount: float, price: float) -> int:
    """Round to nearest lot (100 shares)"""
    raw_qty = amount / price
    rounded = round(raw_qty / 100) * 100
    return max(100, rounded)  # Minimum 1 lot

# Example: 2,500,000 VND / 78,000 = 32.05 → 32 shares
# But minimum lot = 100, so might need adjustment
```

### 6.3. Allocation Adjustment

```python
def adjust_allocations(allocations: Dict, total_qty: int, price: float):
    """Adjust allocations to match total and lot sizes"""
    
    # Step 1: Round each to lot
    rounded = {uid: round_quantity(amt, price) 
               for uid, amt in allocations.items()}
    
    # Step 2: Calculate diff from total
    total_rounded = sum(rounded.values())
    diff = total_qty - total_rounded
    
    # Step 3: Distribute diff to largest allocators
    if diff != 0:
        sorted_users = sorted(rounded.keys(), 
                            key=lambda u: allocations[u], 
                            reverse=True)
        lots_to_distribute = abs(diff) // 100
        for i in range(lots_to_distribute):
            user = sorted_users[i % len(sorted_users)]
            rounded[user] += 100 if diff > 0 else -100
    
    return rounded
```

---

## 7. EXECUTION ENGINE

### 7.1. Parallel Execution

```python
class OrderExecutionEngine:
    """Execute group orders in parallel"""
    
    MAX_SPREAD_MS = 500  # Maximum spread between orders
    MAX_RETRIES = 3
    RETRY_DELAY_MS = 100
    
    async def execute_group_order(
        self, 
        proposal: Proposal, 
        allocations: List[MemberAllocation]
    ) -> GroupOrderExecution:
        
        execution = GroupOrderExecution(
            proposal_id=proposal.id,
            group_id=proposal.group_id,
            allocations=allocations,
            started_at=datetime.utcnow()
        )
        
        # Prepare all orders
        orders = [
            self._prepare_order(alloc, proposal)
            for alloc in allocations
            if alloc.status == AllocationStatus.PENDING
        ]
        
        # Execute in parallel
        start_time = time.time()
        results = await asyncio.gather(
            *[self._submit_order(order) for order in orders],
            return_exceptions=True
        )
        end_time = time.time()
        
        # Process results
        execution.execution_time_ms = int((end_time - start_time) * 1000)
        
        for alloc, result in zip(allocations, results):
            if isinstance(result, Exception):
                alloc.status = AllocationStatus.FAILED
                alloc.error = str(result)
            else:
                alloc.order_id = result.order_id
                alloc.order_status = result.status
        
        # Determine overall status
        successful = sum(1 for a in allocations if a.order_status == OrderStatus.SUBMITTED)
        failed = sum(1 for a in allocations if a.status == AllocationStatus.FAILED)
        
        if successful == len(allocations):
            execution.status = ExecutionStatus.COMPLETED
        elif successful > 0:
            execution.status = ExecutionStatus.PARTIAL
        else:
            execution.status = ExecutionStatus.FAILED
        
        return execution
    
    async def _submit_order(self, order: Order) -> OrderResult:
        """Submit single order with retry logic"""
        for attempt in range(self.MAX_RETRIES):
            try:
                result = await self._broker_service.place_order(
                    account_id=order.broker_account_id,
                    symbol=order.symbol,
                    side=order.side,
                    quantity=order.quantity,
                    order_type=order.order_type,
                    price=order.price
                )
                return result
            except RetryableError as e:
                if attempt < self.MAX_RETRIES - 1:
                    await asyncio.sleep(self.RETRY_DELAY_MS / 1000)
                else:
                    raise
```

### 7.2. Order Status Tracking

```python
class OrderStatusTracker:
    """Track order status and update ledger"""
    
    POLL_INTERVAL_SEC = 5
    MAX_POLL_TIME_SEC = 3600  # 1 hour
    
    async def track_order(self, order: Order):
        """Poll order status until terminal state"""
        start_time = time.time()
        
        while time.time() - start_time < self.MAX_POLL_TIME_SEC:
            status = await self._broker_service.get_order_status(
                account_id=order.broker_account_id,
                order_id=order.broker_order_id
            )
            
            await self._update_order_status(order, status)
            
            if status.status in TERMINAL_STATUSES:
                # Update ledger if filled
                if status.status == OrderStatus.FILLED:
                    await self._update_ledger(order, status)
                # Notify user
                await self._notify_user(order, status)
                break
            
            await asyncio.sleep(self.POLL_INTERVAL_SEC)
```

---

## 8. WORKFLOWS

### 8.1. Individual Order Flow

```
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│  User   │───►│ POST /orders│───►│  Validate   │───►│ Check Buying  │
│         │    │             │    │  Request    │    │ Power/Qty     │
└─────────┘    └─────────────┘    └─────────────┘    └───────────────┘
                                                              │
                                                              ▼
                                                     ┌───────────────┐
                                                     │ Submit to     │
                                                     │ Broker API    │
                                                     └───────────────┘
                                                              │
                                                              ▼
                                                     ┌───────────────┐
                                                     │ Track Status  │
                                                     │ Update Ledger │
                                                     │ Notify User   │
                                                     └───────────────┘
```

### 8.2. Group Order Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                      GROUP ORDER FLOW                                │
└─────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│  1. CREATE PROPOSAL                                                  │
│     Member creates proposal with total amount/quantity               │
└─────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│  2. CALCULATE ALLOCATIONS                                            │
│     Based on allocation method (EQUAL_AMOUNT/EQUAL_PERCENT/CUSTOM)   │
│     Validate all members have sufficient funds                       │
└─────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│  3. VOTING                                                           │
│     UNANIMOUS: Wait for all approve                                  │
│     MAJORITY: Wait for >50% or timeout                              │
│     FOLLOW_LEADER: Wait for veto window                             │
└─────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│  4. APPROVED → RECALCULATE                                           │
│     Remove rejected/vetoed members                                   │
│     Recalculate allocations for participating members               │
└─────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│  5. PARALLEL EXECUTION                                               │
│     Submit all orders within 500ms spread                           │
│     Retry on transient failures                                      │
└─────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│  6. POST-EXECUTION                                                   │
│     Track all order statuses                                         │
│     Update virtual ledger on fills                                   │
│     Notify all members                                               │
└─────────────────────────────────────────────────────────────────────┘
```

### 8.3. Child Request Flow

```
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│  Child  │───►│ Create      │───►│ Validate    │───►│ Check Child   │
│         │    │ Request     │    │ Symbol/Amt  │    │ Limits        │
└─────────┘    └─────────────┘    └─────────────┘    └───────────────┘
                                                              │
                                                              ▼
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│ Parent  │◄───│ Notification│◄───│ AI Risk     │◄───│ Check         │
│         │    │ Sent        │    │ Assessment  │    │ Blacklist     │
└─────────┘    └─────────────┘    └─────────────┘    └───────────────┘
     │
     │ Reviews request
     ▼
┌─────────────────────────────────────────────────────────────────────┐
│                          DECISION                                    │
├─────────────────────────────┬───────────────────────────────────────┤
│         APPROVE             │              REJECT                    │
│             │               │                 │                      │
│             ▼               │                 ▼                      │
│    ┌───────────────┐        │        ┌───────────────┐              │
│    │ Execute on    │        │        │ Notify Child  │              │
│    │ Parent Broker │        │        │ with reason   │              │
│    └───────────────┘        │        └───────────────┘              │
│             │               │                                        │
│             ▼               │                                        │
│    ┌───────────────┐        │                                        │
│    │ Update Child  │        │                                        │
│    │ Virtual Ledger│        │                                        │
│    └───────────────┘        │                                        │
└─────────────────────────────┴───────────────────────────────────────┘
```

---

## 9. BUSINESS RULES

### 9.1. Order Validation Rules

| Rule ID | Description |
|---------|-------------|
| BR-ORD-001 | Quantity phải là bội của 100 |
| BR-ORD-002 | LIMIT price phải trong range floor-ceiling |
| BR-ORD-003 | BUY: Buying power >= order value + fees |
| BR-ORD-004 | SELL: Sellable quantity >= order quantity |
| BR-ORD-005 | Symbol không bị suspended |
| BR-ORD-006 | Trading within market hours |

### 9.2. Group Order Rules

| Rule ID | Description |
|---------|-------------|
| BR-ORD-010 | All participating members must have linked broker |
| BR-ORD-011 | Total allocation = 100% |
| BR-ORD-012 | Each member allocation >= minimum lot value |
| BR-ORD-013 | Parallel execution within 500ms |
| BR-ORD-014 | Rejected members excluded from execution |

### 9.3. Child Order Rules

| Rule ID | Description |
|---------|-------------|
| BR-ORD-020 | Child amount <= daily limit remaining |
| BR-ORD-021 | Child amount <= per-trade limit |
| BR-ORD-022 | Symbol not in blacklist |
| BR-ORD-023 | Request expires after 24 hours |
| BR-ORD-024 | Parent can modify amount (reduce only) |

### 9.4. Fee Structure

| Fee Type | Rate | Note |
|----------|------|------|
| Commission | 0.15% - 0.25% | Varies by broker |
| Tax (Sell only) | 0.1% | Government tax |
| Minimum | 10,000 VND | Per order |

---

## 10. ERROR HANDLING

### 10.1. Error Codes

| Code | HTTP | Description |
|------|------|-------------|
| ERR_INVALID_SYMBOL | 400 | Symbol không hợp lệ |
| ERR_INVALID_QUANTITY | 400 | Quantity không hợp lệ |
| ERR_INVALID_PRICE | 400 | Price không trong range |
| ERR_INSUFFICIENT_BUYING_POWER | 400 | Không đủ sức mua |
| ERR_INSUFFICIENT_QUANTITY | 400 | Không đủ số lượng |
| ERR_SYMBOL_SUSPENDED | 400 | Mã bị tạm ngưng |
| ERR_MARKET_CLOSED | 400 | Ngoài giờ giao dịch |
| ERR_ORDER_NOT_FOUND | 404 | Lệnh không tồn tại |
| ERR_ORDER_NOT_CANCELLABLE | 400 | Không thể hủy |
| ERR_CHILD_LIMIT_EXCEEDED | 400 | Vượt limit của child |
| ERR_BLACKLISTED_SYMBOL | 400 | Symbol trong blacklist |
| ERR_REQUEST_EXPIRED | 400 | Request đã hết hạn |
| ERR_BROKER_TIMEOUT | 504 | Broker không phản hồi |

---

## 11. TEST CASES

### 11.1. Individual Order Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-ORD-001 | Place valid LIMIT BUY | 201, Submitted |
| TC-ORD-002 | Place with insufficient funds | 400, Error |
| TC-ORD-003 | Place SELL more than owned | 400, Error |
| TC-ORD-004 | Cancel pending order | 200, Cancelled |
| TC-ORD-005 | Cancel filled order | 400, Error |

### 11.2. Group Order Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-ORD-G001 | Execute approved proposal | Orders placed |
| TC-ORD-G002 | Execute within 500ms | Timing verified |
| TC-ORD-G003 | Execute with one broker fail | PARTIAL |
| TC-ORD-G004 | Exclude rejected members | Correct allocations |

### 11.3. Child Request Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-ORD-C001 | Child within limit | 201, Request created |
| TC-ORD-C002 | Child exceed limit | 400, Error |
| TC-ORD-C003 | Parent approve | Order executed |
| TC-ORD-C004 | Parent reject | Request rejected |
| TC-ORD-C005 | Request expires | Status EXPIRED |

---

*Document Version: 1.0 | Last Updated: 2025-12-22 | Status: Draft*
