# MODULE 06: VIRTUAL LEDGER

| **Module** | Virtual Ledger |
| :--- | :--- |
| **Version** | 1.0 |
| **Status** | Draft |
| **Priority** | P0 - Critical |
| **Owner** | Backend Team |

---

## 📋 MỤC LỤC

1. [Tổng quan Module](#1-tổng-quan-module)
2. [Concept: Virtual Ledger](#2-concept-virtual-ledger)
3. [Use Cases](#3-use-cases)
4. [Data Models](#4-data-models)
5. [API Specifications](#5-api-specifications)
6. [Ledger Operations](#6-ledger-operations)
7. [Workflows](#7-workflows)
8. [Business Rules](#8-business-rules)
9. [Error Handling](#9-error-handling)
10. [Test Cases](#10-test-cases)

---

## 1. TỔNG QUAN MODULE

### 1.1. Mục đích
Module Virtual Ledger giải quyết vấn đề **ownership tracking** trong non-custodial platform:
- Track ownership khi nhiều người cùng mua qua 1 broker account
- Track virtual positions cho child trong FAMILY group
- Hỗ trợ transfer/gift ("Lì xì") giữa các thành viên
- Cung cấp portfolio aggregation từ nhiều sources

### 1.2. Key Concept: Non-custodial Ledger

```
┌─────────────────────────────────────────────────────────────────────┐
│                    NON-CUSTODIAL ARCHITECTURE                        │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│   PHYSICAL LAYER                VIRTUAL LAYER                        │
│   (Broker Accounts)             (SmartVest Ledger)                  │
│                                                                      │
│   ┌──────────────┐             ┌───────────────────────────────────┐│
│   │ Dad's TCBS   │             │      Group "Family Invest"         ││
│   │ Account      │             │                                    ││
│   │              │             │  Virtual Position: HPG             ││
│   │ HPG: 1000    │────────────►│  ├─ Dad:  500 (50%)               ││
│   │ VNM: 500     │             │  ├─ Mom:  300 (30%)               ││
│   │              │             │  └─ Son:  200 (20%)               ││
│   │ (Physical    │             │                                    ││
│   │  ownership:  │             │  Virtual Position: VNM             ││
│   │  100% Dad)   │             │  ├─ Dad:  250 (50%)               ││
│   │              │             │  └─ Son:  250 (50%)               ││
│   └──────────────┘             └───────────────────────────────────┘│
│                                                                      │
│   IMPORTANT: Dad legally owns ALL shares                            │
│   Virtual ledger is for internal tracking only                       │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

### 1.3. Virtual Ledger Uses

| Use Case | Description |
|----------|-------------|
| **Group Investing** | Track fractional ownership when group buys together |
| **Family Mode** | Track child's virtual portfolio within parent's account |
| **Gift/Lì xì** | Transfer virtual ownership between family members |
| **Portfolio View** | Aggregate positions from multiple brokers + virtual |

---

## 2. CONCEPT: VIRTUAL LEDGER

### 2.1. Double-Entry Ledger

Mỗi transaction tạo 2 entries (debit & credit):

```
┌─────────────────────────────────────────────────────────────────────┐
│                    EXAMPLE: GROUP BUY HPG                            │
├─────────────────────────────────────────────────────────────────────┤
│ Date: 2025-12-22                                                     │
│ Group: Family Invest                                                 │
│ Action: BUY 1000 HPG @ 30,000 VND (via Dad's account)               │
│                                                                      │
│ LEDGER ENTRIES:                                                      │
│ ┌─────────────────────────────────────────────────────────────────┐ │
│ │ Entry 1 (Credit - Position increases)                           │ │
│ │ Account: Group "Family Invest" / HPG                            │ │
│ │ Credit: +1000 shares                                            │ │
│ └─────────────────────────────────────────────────────────────────┘ │
│                                                                      │
│ ALLOCATION ENTRIES:                                                  │
│ ┌─────────────────────────────────────────────────────────────────┐ │
│ │ Entry 2 (Allocation)                                            │ │
│ │ Dad:  +500 shares (50%) - invested 15,000,000 VND               │ │
│ │ Mom:  +300 shares (30%) - invested 9,000,000 VND                │ │
│ │ Son:  +200 shares (20%) - invested 6,000,000 VND                │ │
│ └─────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
```

### 2.2. Entry Types

| Type | Description | Example |
|------|-------------|---------|
| **BUY** | Increase position from purchase | Group buy order filled |
| **SELL** | Decrease position from sale | Group sell order filled |
| **TRANSFER_IN** | Receive from another member | Gift/Lì xì received |
| **TRANSFER_OUT** | Send to another member | Gift/Lì xì sent |
| **DIVIDEND** | Dividend allocation | Company pays dividend |
| **ADJUSTMENT** | Manual correction | Error correction |

### 2.3. Ledger vs Physical Reality

| Aspect | Physical (Broker) | Virtual (Ledger) |
|--------|-------------------|------------------|
| **Legal ownership** | Account holder | Internal tracking |
| **Dividend received** | Account holder | Allocated per ledger |
| **Tax liability** | Account holder | Informational only |
| **Sellable** | Account holder decides | Per ledger + agreement |
| **Transfer** | Broker transfer | Instant ledger update |

---

## 3. USE CASES

### UC-LED-001: Record Group Buy

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-LED-001 |
| **Name** | Record Group Buy |
| **Actor** | System |
| **Priority** | P0 |
| **Precondition** | Group order filled |
| **Postcondition** | Virtual positions updated |

**Main Flow:**
1. Group order filled at broker
2. System creates GroupLedger entry
3. System creates allocation entries per member
4. System updates virtual positions
5. System notifies members

---

### UC-LED-002: Record Group Sell

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-LED-002 |
| **Name** | Record Group Sell |
| **Actor** | System |
| **Priority** | P0 |
| **Precondition** | Group owns position |
| **Postcondition** | Virtual positions reduced |

**Main Flow:**
1. Group sell order filled at broker
2. System creates GroupLedger SELL entry
3. System creates debit entries per member
4. System calculates realized P&L per member
5. System updates virtual positions
6. System notifies members

---

### UC-LED-003: Transfer Between Members (Lì xì)

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-LED-003 |
| **Name** | Gift/Lì xì Transfer |
| **Actor** | User (sender) |
| **Priority** | P1 |
| **Precondition** | Sender owns virtual position |
| **Postcondition** | Ownership transferred |

**Main Flow:**
1. Sender selects recipient (family member)
2. Sender selects shares and quantity
3. System validates sender owns quantity
4. Sender confirms with PIN/biometric
5. System creates TRANSFER_OUT for sender
6. System creates TRANSFER_IN for recipient
7. System notifies both parties
8. (Optional) Festive animation for Lì xì

---

### UC-LED-004: View Virtual Portfolio

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-LED-004 |
| **Name** | View Virtual Portfolio |
| **Actor** | User |
| **Priority** | P0 |
| **Postcondition** | Portfolio displayed |

**Main Flow:**
1. User opens portfolio
2. System aggregates:
   - Physical positions (own broker accounts)
   - Virtual positions (from groups)
3. System fetches current prices
4. System calculates totals, P&L
5. Display unified portfolio view

---

### UC-LED-005: Allocate Dividend

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-LED-005 |
| **Name** | Dividend Allocation |
| **Actor** | System |
| **Priority** | P1 |
| **Precondition** | Dividend received in broker account |
| **Postcondition** | Dividend allocated per ledger |

**Main Flow:**
1. Broker receives dividend
2. System detects dividend event
3. System looks up position at ex-date
4. System allocates dividend per virtual ownership
5. System creates DIVIDEND entries
6. System notifies members
7. (Optional) Cash transfer to members or reinvest

---

### UC-LED-006: Get Position History

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-LED-006 |
| **Name** | Position History |
| **Actor** | User |
| **Priority** | P1 |
| **Postcondition** | History displayed |

---

## 4. DATA MODELS

### 4.1. GroupLedger Entity

```python
class GroupLedger(AggregateRoot):
    """Ledger for a group - tracks all positions and entries"""
    
    id: str                           # Ledger ID (UUID)
    group_id: str                     # Group this ledger belongs to
    
    # Aggregate positions
    positions: Dict[str, VirtualPosition]  # symbol -> position
    
    # Entry history
    entries: List[LedgerEntry]
    
    # Summary
    total_invested: float             # Total VND invested
    total_realized_pnl: float         # Realized P&L
    
    created_at: datetime
    updated_at: datetime
```

### 4.2. VirtualPosition

```python
@dataclass
class VirtualPosition:
    """Virtual position for a symbol within a group"""
    
    symbol: str
    total_quantity: int               # Total shares
    average_price: float              # Weighted average cost
    
    # Per-member breakdown
    member_allocations: Dict[str, MemberPosition]  # user_id -> position
    
    # Current value (updated periodically)
    current_price: float
    current_value: float
    unrealized_pnl: float
    unrealized_pnl_percent: float
    
    last_updated: datetime
```

### 4.3. MemberPosition

```python
@dataclass
class MemberPosition:
    """Single member's allocation within a virtual position"""
    
    user_id: str
    quantity: int
    average_price: float              # Member's cost basis
    invested_amount: float
    
    # Current
    current_value: float
    unrealized_pnl: float
    unrealized_pnl_percent: float
    
    # Realized (from sells)
    realized_pnl: float
```

### 4.4. LedgerEntry

```python
@dataclass
class LedgerEntry:
    """Single entry in the ledger"""
    
    id: str
    ledger_id: str
    
    # Type
    entry_type: LedgerEntryType       # BUY, SELL, TRANSFER_IN, etc.
    
    # Position
    symbol: str
    quantity: int                     # Positive for credit, negative for debit
    price: float                      # Price per share
    total_value: float                # quantity * price
    
    # Source
    order_id: Optional[str]           # Related order
    transfer_id: Optional[str]        # Related transfer
    
    # Allocations
    allocations: List[AllocationEntry]
    
    # Notes
    notes: Optional[str]
    
    created_at: datetime
    created_by: str
```

### 4.5. AllocationEntry

```python
@dataclass
class AllocationEntry:
    """Allocation to a specific member"""
    
    id: str
    entry_id: str
    user_id: str
    
    quantity: int
    price: float
    value: float
    
    # For transfers
    counterparty_id: Optional[str]    # Other party in transfer
```

### 4.6. Transfer

```python
@dataclass
class Transfer:
    """Gift/Lì xì transfer between members"""
    
    id: str
    group_id: str
    
    # Parties
    sender_id: str
    recipient_id: str
    
    # Asset
    symbol: str
    quantity: int
    value_at_transfer: float
    
    # Type
    transfer_type: TransferType       # GIFT, LI_XI, INTERNAL
    
    # Verification
    sender_confirmed: bool
    confirmation_method: str          # PIN, BIOMETRIC
    
    # Status
    status: TransferStatus            # PENDING, COMPLETED, CANCELLED
    
    # Message (for Lì xì)
    message: Optional[str]            # "Chúc con học giỏi!"
    
    created_at: datetime
    completed_at: Optional[datetime]
```

### 4.7. Enums

```python
class LedgerEntryType(str, Enum):
    BUY = "BUY"
    SELL = "SELL"
    TRANSFER_IN = "TRANSFER_IN"
    TRANSFER_OUT = "TRANSFER_OUT"
    DIVIDEND = "DIVIDEND"
    STOCK_DIVIDEND = "STOCK_DIVIDEND"
    ADJUSTMENT = "ADJUSTMENT"
    INITIAL = "INITIAL"

class TransferType(str, Enum):
    GIFT = "GIFT"
    LI_XI = "LI_XI"                    # Tết gift
    INTERNAL = "INTERNAL"              # Internal rebalance

class TransferStatus(str, Enum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"
```

---

## 5. API SPECIFICATIONS

### 5.1. GET /api/v1/ledger/{group_id}

**Lấy ledger của group**

**Request:**
```http
GET /api/v1/ledger/group-uuid
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "id": "ledger-uuid",
    "group_id": "group-uuid",
    "group_name": "Family Invest",
    "positions": [
      {
        "symbol": "HPG",
        "company_name": "Hoa Phat Group",
        "total_quantity": 1000,
        "average_price": 30000,
        "current_price": 32000,
        "current_value": 32000000,
        "invested": 30000000,
        "unrealized_pnl": 2000000,
        "unrealized_pnl_percent": 6.67,
        "member_positions": [
          {
            "user_id": "dad-uuid",
            "user_name": "Nguyen Van A",
            "quantity": 500,
            "percent": 50,
            "average_price": 30000,
            "invested": 15000000,
            "current_value": 16000000,
            "unrealized_pnl": 1000000,
            "unrealized_pnl_percent": 6.67
          },
          {
            "user_id": "mom-uuid",
            "user_name": "Tran Thi B",
            "quantity": 300,
            "percent": 30,
            "average_price": 30000,
            "invested": 9000000,
            "current_value": 9600000,
            "unrealized_pnl": 600000,
            "unrealized_pnl_percent": 6.67
          },
          {
            "user_id": "son-uuid",
            "user_name": "Nguyen Van C",
            "quantity": 200,
            "percent": 20,
            "average_price": 30000,
            "invested": 6000000,
            "current_value": 6400000,
            "unrealized_pnl": 400000,
            "unrealized_pnl_percent": 6.67
          }
        ]
      },
      {
        "symbol": "VNM",
        "company_name": "Vietnam Dairy Products",
        "total_quantity": 500,
        "average_price": 78000,
        "current_price": 80000,
        "current_value": 40000000,
        "invested": 39000000,
        "unrealized_pnl": 1000000,
        "unrealized_pnl_percent": 2.56,
        "member_positions": [
          {
            "user_id": "dad-uuid",
            "user_name": "Nguyen Van A",
            "quantity": 250,
            "percent": 50,
            "average_price": 78000,
            "invested": 19500000,
            "current_value": 20000000,
            "unrealized_pnl": 500000,
            "unrealized_pnl_percent": 2.56
          },
          {
            "user_id": "son-uuid",
            "user_name": "Nguyen Van C",
            "quantity": 250,
            "percent": 50,
            "average_price": 78000,
            "invested": 19500000,
            "current_value": 20000000,
            "unrealized_pnl": 500000,
            "unrealized_pnl_percent": 2.56
          }
        ]
      }
    ],
    "summary": {
      "total_invested": 69000000,
      "total_current_value": 72000000,
      "total_unrealized_pnl": 3000000,
      "total_unrealized_pnl_percent": 4.35,
      "total_realized_pnl": 500000
    },
    "last_updated": "2025-12-22T10:00:00Z"
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.2. GET /api/v1/ledger/{group_id}/positions/{symbol}

**Chi tiết một position**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "symbol": "HPG",
    "company_name": "Hoa Phat Group",
    "sector": "Materials",
    "total_quantity": 1000,
    "average_price": 30000,
    "current_price": 32000,
    "current_value": 32000000,
    "invested": 30000000,
    "unrealized_pnl": 2000000,
    "unrealized_pnl_percent": 6.67,
    "realized_pnl": 500000,
    "total_dividends_received": 200000,
    "member_positions": [...],
    "transaction_history": [
      {
        "id": "entry-1",
        "type": "BUY",
        "date": "2025-12-01T10:00:00Z",
        "quantity": 1000,
        "price": 30000,
        "value": 30000000,
        "allocations": [
          {"user_name": "Nguyen Van A", "quantity": 500},
          {"user_name": "Tran Thi B", "quantity": 300},
          {"user_name": "Nguyen Van C", "quantity": 200}
        ]
      },
      {
        "id": "entry-2",
        "type": "DIVIDEND",
        "date": "2025-12-15T10:00:00Z",
        "amount_per_share": 200,
        "total_amount": 200000,
        "allocations": [
          {"user_name": "Nguyen Van A", "amount": 100000},
          {"user_name": "Tran Thi B", "amount": 60000},
          {"user_name": "Nguyen Van C", "amount": 40000}
        ]
      }
    ]
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.3. GET /api/v1/ledger/{group_id}/entries

**Lịch sử ledger entries**

**Request:**
```http
GET /api/v1/ledger/group-uuid/entries?symbol=HPG&type=BUY&limit=50
Authorization: Bearer {access_token}
```

**Query Parameters:**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| symbol | string | all | Filter by symbol |
| type | enum | all | BUY, SELL, TRANSFER, etc |
| user_id | string | all | Filter by member |
| from_date | date | 90 days ago | Start date |
| to_date | date | today | End date |
| limit | int | 50 | Max results |
| cursor | string | null | Pagination |

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "entries": [
      {
        "id": "entry-uuid-1",
        "type": "BUY",
        "symbol": "HPG",
        "quantity": 1000,
        "price": 30000,
        "total_value": 30000000,
        "order_id": "order-uuid",
        "allocations": [
          {"user_id": "dad-uuid", "user_name": "Nguyen Van A", "quantity": 500, "value": 15000000},
          {"user_id": "mom-uuid", "user_name": "Tran Thi B", "quantity": 300, "value": 9000000},
          {"user_id": "son-uuid", "user_name": "Nguyen Van C", "quantity": 200, "value": 6000000}
        ],
        "created_at": "2025-12-01T10:00:00Z"
      }
    ],
    "total": 15,
    "next_cursor": "cursor-xxx"
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.4. GET /api/v1/ledger/my-positions

**Lấy tất cả virtual positions của user**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "positions": [
      {
        "group_id": "group-uuid-1",
        "group_name": "Family Invest",
        "group_type": "FAMILY",
        "positions": [
          {
            "symbol": "HPG",
            "quantity": 500,
            "average_price": 30000,
            "current_price": 32000,
            "current_value": 16000000,
            "unrealized_pnl": 1000000,
            "unrealized_pnl_percent": 6.67
          }
        ],
        "total_value": 36000000
      },
      {
        "group_id": "group-uuid-2",
        "group_name": "Squad Investment",
        "group_type": "FRIENDS",
        "positions": [
          {
            "symbol": "FPT",
            "quantity": 100,
            "average_price": 90000,
            "current_price": 95000,
            "current_value": 9500000,
            "unrealized_pnl": 500000,
            "unrealized_pnl_percent": 5.56
          }
        ],
        "total_value": 9500000
      }
    ],
    "summary": {
      "total_groups": 2,
      "total_virtual_value": 45500000,
      "total_unrealized_pnl": 1500000
    }
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.5. POST /api/v1/ledger/{group_id}/transfers

**Tạo transfer (Gift/Lì xì)**

**Request:**
```http
POST /api/v1/ledger/group-uuid/transfers
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "recipient_id": "son-uuid",
  "symbol": "VNM",
  "quantity": 50,
  "transfer_type": "LI_XI",
  "message": "Chúc con năm mới học giỏi! 🧧"
}
```

**Response - Success (201):**
```json
{
  "success": true,
  "data": {
    "id": "transfer-uuid",
    "sender_id": "dad-uuid",
    "sender_name": "Nguyen Van A",
    "recipient_id": "son-uuid",
    "recipient_name": "Nguyen Van C",
    "symbol": "VNM",
    "quantity": 50,
    "value_at_transfer": 4000000,
    "transfer_type": "LI_XI",
    "message": "Chúc con năm mới học giỏi! 🧧",
    "status": "PENDING",
    "requires_confirmation": true
  },
  "message": "Transfer created, please confirm",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.6. POST /api/v1/ledger/{group_id}/transfers/{transfer_id}/confirm

**Xác nhận transfer**

**Request:**
```http
POST /api/v1/ledger/group-uuid/transfers/transfer-uuid/confirm
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "pin": "123456"
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "id": "transfer-uuid",
    "status": "COMPLETED",
    "sender_new_quantity": 200,
    "recipient_new_quantity": 100,
    "completed_at": "2025-12-22T10:01:00Z"
  },
  "message": "Transfer completed! 🧧",
  "timestamp": "2025-12-22T10:01:00Z"
}
```

---

### 5.7. GET /api/v1/ledger/{group_id}/transfers

**Lịch sử transfers**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "transfers": [
      {
        "id": "transfer-uuid",
        "sender_name": "Nguyen Van A",
        "recipient_name": "Nguyen Van C",
        "symbol": "VNM",
        "quantity": 50,
        "value_at_transfer": 4000000,
        "transfer_type": "LI_XI",
        "message": "Chúc con năm mới học giỏi! 🧧",
        "status": "COMPLETED",
        "completed_at": "2025-12-22T10:01:00Z"
      }
    ],
    "total": 5
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.8. DELETE /api/v1/ledger/{group_id}/transfers/{transfer_id}

**Hủy transfer (only if PENDING)**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "id": "transfer-uuid",
    "status": "CANCELLED"
  },
  "message": "Transfer cancelled",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.9. GET /api/v1/ledger/{group_id}/dividends

**Lịch sử cổ tức**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "dividends": [
      {
        "id": "div-uuid",
        "symbol": "HPG",
        "ex_date": "2025-12-10",
        "payment_date": "2025-12-15",
        "dividend_per_share": 200,
        "total_shares": 1000,
        "total_amount": 200000,
        "allocations": [
          {"user_id": "dad-uuid", "user_name": "Nguyen Van A", "shares": 500, "amount": 100000},
          {"user_id": "mom-uuid", "user_name": "Tran Thi B", "shares": 300, "amount": 60000},
          {"user_id": "son-uuid", "user_name": "Nguyen Van C", "shares": 200, "amount": 40000}
        ]
      }
    ],
    "total_dividends": 200000
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.10. POST /api/v1/ledger/{group_id}/recalculate

**Admin: Recalculate ledger**

**Request:**
```http
POST /api/v1/ledger/group-uuid/recalculate
Authorization: Bearer {access_token}  # Admin only
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "ledger_id": "ledger-uuid",
    "positions_updated": 3,
    "discrepancies_found": 0
  },
  "message": "Ledger recalculated",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

## 6. LEDGER OPERATIONS

### 6.1. Record Buy Operation

```python
class LedgerService:
    async def record_buy(
        self,
        group_id: str,
        order: Order,
        allocations: List[MemberAllocation]
    ) -> Result[LedgerEntry]:
        """Record group buy in ledger"""
        
        ledger = await self._get_ledger(group_id)
        
        # Create entry
        entry = LedgerEntry(
            id=str(uuid4()),
            ledger_id=ledger.id,
            entry_type=LedgerEntryType.BUY,
            symbol=order.symbol,
            quantity=order.filled_quantity,
            price=order.filled_price,
            total_value=order.filled_quantity * order.filled_price,
            order_id=order.id,
            allocations=[
                AllocationEntry(
                    user_id=a.user_id,
                    quantity=a.filled_quantity,
                    price=order.filled_price,
                    value=a.filled_quantity * order.filled_price
                )
                for a in allocations
            ]
        )
        
        # Update position
        position = ledger.get_or_create_position(order.symbol)
        for alloc in entry.allocations:
            position.add_member_position(
                user_id=alloc.user_id,
                quantity=alloc.quantity,
                price=alloc.price
            )
        
        ledger.add_entry(entry)
        await self._repository.update(ledger)
        
        return Result.ok(entry)
```

### 6.2. Record Sell Operation

```python
async def record_sell(
    self,
    group_id: str,
    order: Order,
    allocations: List[MemberAllocation]
) -> Result[LedgerEntry]:
    """Record group sell in ledger"""
    
    ledger = await self._get_ledger(group_id)
    position = ledger.get_position(order.symbol)
    
    if not position:
        return Result.fail("Position not found")
    
    # Calculate realized P&L per member
    entry = LedgerEntry(
        entry_type=LedgerEntryType.SELL,
        symbol=order.symbol,
        quantity=-order.filled_quantity,  # Negative for sell
        price=order.filled_price,
        allocations=[]
    )
    
    for alloc in allocations:
        member_pos = position.get_member_position(alloc.user_id)
        
        # FIFO cost basis
        cost_basis = member_pos.average_price * alloc.filled_quantity
        proceeds = alloc.filled_quantity * order.filled_price
        realized_pnl = proceeds - cost_basis
        
        entry.allocations.append(AllocationEntry(
            user_id=alloc.user_id,
            quantity=-alloc.filled_quantity,
            price=order.filled_price,
            value=proceeds,
            realized_pnl=realized_pnl
        ))
        
        # Update member position
        member_pos.reduce(alloc.filled_quantity)
    
    ledger.add_entry(entry)
    return Result.ok(entry)
```

### 6.3. Execute Transfer

```python
async def execute_transfer(
    self,
    group_id: str,
    transfer: Transfer
) -> Result[Transfer]:
    """Execute gift/lì xì transfer"""
    
    ledger = await self._get_ledger(group_id)
    position = ledger.get_position(transfer.symbol)
    
    sender_pos = position.get_member_position(transfer.sender_id)
    if sender_pos.quantity < transfer.quantity:
        return Result.fail("Insufficient quantity")
    
    # Create TRANSFER_OUT entry
    out_entry = LedgerEntry(
        entry_type=LedgerEntryType.TRANSFER_OUT,
        symbol=transfer.symbol,
        quantity=-transfer.quantity,
        price=transfer.value_at_transfer / transfer.quantity,
        allocations=[
            AllocationEntry(
                user_id=transfer.sender_id,
                quantity=-transfer.quantity,
                counterparty_id=transfer.recipient_id
            )
        ]
    )
    
    # Create TRANSFER_IN entry
    in_entry = LedgerEntry(
        entry_type=LedgerEntryType.TRANSFER_IN,
        symbol=transfer.symbol,
        quantity=transfer.quantity,
        price=sender_pos.average_price,  # Transfer at sender's cost basis
        allocations=[
            AllocationEntry(
                user_id=transfer.recipient_id,
                quantity=transfer.quantity,
                counterparty_id=transfer.sender_id
            )
        ]
    )
    
    # Update positions
    sender_pos.reduce(transfer.quantity)
    recipient_pos = position.get_or_create_member_position(transfer.recipient_id)
    recipient_pos.add(transfer.quantity, sender_pos.average_price)
    
    ledger.add_entry(out_entry)
    ledger.add_entry(in_entry)
    
    transfer.status = TransferStatus.COMPLETED
    transfer.completed_at = datetime.utcnow()
    
    return Result.ok(transfer)
```

---

## 7. WORKFLOWS

### 7.1. Group Buy Recording Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                    GROUP BUY → LEDGER UPDATE                         │
└─────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│  1. ORDER FILLED EVENT                                               │
│     Broker confirms order filled with quantity & price               │
└─────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│  2. CREATE LEDGER ENTRY                                              │
│     Type: BUY                                                        │
│     Symbol, Quantity, Price, Order ID                                │
└─────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│  3. CREATE ALLOCATION ENTRIES                                        │
│     For each participating member:                                   │
│     - Quantity based on allocation %                                 │
│     - Price = fill price                                             │
│     - Value = quantity × price                                       │
└─────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│  4. UPDATE VIRTUAL POSITION                                          │
│     Update total position                                            │
│     Update each member's position                                    │
│     Recalculate average prices                                       │
└─────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│  5. NOTIFY MEMBERS                                                   │
│     Push notification with details                                   │
│     Update portfolio view                                            │
└─────────────────────────────────────────────────────────────────────┘
```

### 7.2. Gift Transfer Flow (Lì xì)

```
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│  Dad    │───►│ Select Son  │───►│ Select VNM  │───►│ Enter Qty: 50 │
│ (sender)│    │ as recipient│    │ shares      │    │ Lì xì type    │
└─────────┘    └─────────────┘    └─────────────┘    └───────────────┘
                                                              │
                                                              ▼
                                                     ┌───────────────┐
                                                     │ Add message:  │
                                                     │ "Chúc con..." │
                                                     └───────────────┘
                                                              │
                                                              ▼
                                                     ┌───────────────┐
                                                     │ Confirm PIN   │
                                                     │ / Biometric   │
                                                     └───────────────┘
                                                              │
                                                              ▼
                    ┌─────────────────────────────────────────────────┐
                    │                   SYSTEM                         │
                    ├─────────────────────────────────────────────────┤
                    │ 1. Validate sender has 50+ VNM                  │
                    │ 2. Create TRANSFER_OUT entry for Dad            │
                    │ 3. Create TRANSFER_IN entry for Son             │
                    │ 4. Update Dad's position: -50 VNM               │
                    │ 5. Update Son's position: +50 VNM               │
                    │ 6. Notify both parties                          │
                    │ 7. Show festive Lì xì animation 🧧              │
                    └─────────────────────────────────────────────────┘
```

---

## 8. BUSINESS RULES

### 8.1. Ledger Rules

| Rule ID | Description |
|---------|-------------|
| BR-LED-001 | Sum of member quantities = total position quantity |
| BR-LED-002 | Double-entry: every change has corresponding entry |
| BR-LED-003 | Entries are immutable (corrections via ADJUSTMENT) |
| BR-LED-004 | Average price updated on each buy using weighted avg |
| BR-LED-005 | Transfer uses sender's cost basis |

### 8.2. Transfer Rules

| Rule ID | Description |
|---------|-------------|
| BR-LED-010 | Sender must own >= transfer quantity |
| BR-LED-011 | Transfer requires PIN/biometric confirmation |
| BR-LED-012 | Only transfer within same group |
| BR-LED-013 | LI_XI type only available to FAMILY group |
| BR-LED-014 | Transfer pending auto-cancels after 24h |

### 8.3. Dividend Rules

| Rule ID | Description |
|---------|-------------|
| BR-LED-020 | Dividend allocated based on position at ex-date |
| BR-LED-021 | Cash dividend requires manual distribution |
| BR-LED-022 | Stock dividend automatically adds shares |

---

## 9. ERROR HANDLING

### 9.1. Error Codes

| Code | HTTP | Description |
|------|------|-------------|
| ERR_LEDGER_NOT_FOUND | 404 | Ledger không tồn tại |
| ERR_POSITION_NOT_FOUND | 404 | Position không tồn tại |
| ERR_INSUFFICIENT_QUANTITY | 400 | Không đủ số lượng |
| ERR_TRANSFER_NOT_FOUND | 404 | Transfer không tồn tại |
| ERR_TRANSFER_ALREADY_COMPLETED | 400 | Transfer đã hoàn thành |
| ERR_INVALID_RECIPIENT | 400 | Recipient không hợp lệ |
| ERR_CONFIRMATION_FAILED | 400 | PIN/biometric sai |
| ERR_SAME_SENDER_RECIPIENT | 400 | Sender = recipient |

---

## 10. TEST CASES

### 10.1. Ledger Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-LED-001 | Record buy entry | Position increased |
| TC-LED-002 | Record sell entry | Position decreased, P&L calculated |
| TC-LED-003 | Get group ledger | All positions returned |
| TC-LED-004 | Get entry history | Entries with allocations |

### 10.2. Transfer Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-LED-T001 | Valid transfer | Completed |
| TC-LED-T002 | Transfer > owned | Error |
| TC-LED-T003 | Cancel pending transfer | Cancelled |
| TC-LED-T004 | Cancel completed transfer | Error |
| TC-LED-T005 | Transfer to non-member | Error |

### 10.3. Dividend Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-LED-D001 | Allocate cash dividend | Correct amounts |
| TC-LED-D002 | Allocate stock dividend | Positions increased |

---

*Document Version: 1.0 | Last Updated: 2025-12-22 | Status: Draft*
