# MODULE 07: FAMILY INVESTING

| **Module** | Family Investing |
| :--- | :--- |
| **Version** | 1.0 |
| **Status** | Draft |
| **Priority** | P0 - Critical |
| **Owner** | Product + Backend Team |

---

## 📋 MỤC LỤC

1. [Tổng quan Module](#1-tổng-quan-module)
2. [Kids Mode Concept](#2-kids-mode-concept)
3. [Use Cases](#3-use-cases)
4. [Data Models](#4-data-models)
5. [API Specifications](#5-api-specifications)
6. [Parental Controls](#6-parental-controls)
7. [Gamification System](#7-gamification-system)
8. [Educational Content](#8-educational-content)
9. [Workflows](#9-workflows)
10. [Business Rules](#10-business-rules)
11. [Error Handling](#11-error-handling)
12. [Test Cases](#12-test-cases)

---

## 1. TỔNG QUAN MODULE

### 1.1. Mục đích
Module Family Investing cung cấp trải nghiệm đầu tư an toàn cho trẻ em (7-17 tuổi) dưới sự giám sát của phụ huynh:

- **Kids Mode**: Giao diện thân thiện cho trẻ
- **Parental Controls**: Giới hạn, blacklist, phê duyệt
- **Education First**: Học trước khi đầu tư thật
- **Gamification**: Rewards, badges, streaks để tạo thói quen

### 1.2. Target Users

| Role | Age | Description |
|------|-----|-------------|
| **PARENT** | 18+ | Phụ huynh với quyền giám sát toàn diện |
| **CHILD** | 7-12 | Trẻ nhỏ - Cần parent approval cho mọi giao dịch |
| **TEEN** | 13-17 | Thiếu niên - Có thể tự giao dịch trong limits |

### 1.3. Safety-First Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                    FAMILY INVEST SAFETY LAYERS                       │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Layer 1: ACCOUNT STRUCTURE                                         │
│  ┌─────────────────────────────────────────────────────────────────┐│
│  │ Parent owns broker account                                       ││
│  │ Child has VIRTUAL positions only (no real account)              ││
│  │ All trades execute via parent's account                         ││
│  └─────────────────────────────────────────────────────────────────┘│
│                                                                      │
│  Layer 2: PARENTAL CONTROLS                                         │
│  ┌─────────────────────────────────────────────────────────────────┐│
│  │ • Daily spending limit (default 1M VND)                         ││
│  │ • Per-trade limit (default 500K VND)                            ││
│  │ • Blacklist symbols (penny stocks, crypto, etc.)                ││
│  │ • Whitelist only (optional - only approved stocks)              ││
│  │ • Trading hours (optional - only 9AM-3PM)                       ││
│  └─────────────────────────────────────────────────────────────────┘│
│                                                                      │
│  Layer 3: APPROVAL WORKFLOW                                         │
│  ┌─────────────────────────────────────────────────────────────────┐│
│  │ CHILD (7-12): EVERY trade requires parent approval              ││
│  │ TEEN (13-17): Within limits = auto, exceed = approval           ││
│  └─────────────────────────────────────────────────────────────────┘│
│                                                                      │
│  Layer 4: AI SAFETY                                                  │
│  ┌─────────────────────────────────────────────────────────────────┐│
│  │ • Risk scoring on every child request                           ││
│  │ • Pattern detection (unusual behavior)                          ││
│  │ • Age-appropriate explanations                                  ││
│  └─────────────────────────────────────────────────────────────────┘│
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 2. KIDS MODE CONCEPT

### 2.1. Simplified UI

| Adult UI | Kids Mode UI |
|----------|--------------|
| Complex charts | Simple price ↑↓ with colors |
| Technical indicators | "Is the stock going up or down?" |
| Order types (LIMIT, MARKET, ATO) | Just BUY/SELL with amount |
| P&L percentages | "You made/lost X VND" |
| Company fundamentals | "What does this company do?" |

### 2.2. Visual Design

```
┌─────────────────────────────────────────────────────────────────────┐
│                        KIDS MODE PORTFOLIO                           │
├─────────────────────────────────────────────────────────────────────┤
│  💰 Your Money: 5,000,000 VND                                        │
│  📈 Today: +150,000 VND (+3%) 🎉                                    │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐      │
│  │ 🥛 Vinamilk    │  │ 📱 FPT          │  │ 🏠 Vinhomes     │      │
│  │ VNM            │  │ FPT             │  │ VHM            │      │
│  │                │  │                 │  │                │      │
│  │ 100 shares     │  │ 50 shares       │  │ 20 shares      │      │
│  │ ↑ +200K (+5%)  │  │ ↓ -50K (-2%)   │  │ ↑ +100K (+3%) │      │
│  │ 🟢🟢🟢🟢🟢     │  │ 🔴🟢🟢🟢🟢     │  │ 🟢🟢🟢🟢⚪     │      │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘      │
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────────┐│
│  │ 🎯 Daily Quest: Learn about 1 company → 50 XP                   ││
│  │ 🔥 Streak: 7 days! Keep checking your portfolio                 ││
│  └─────────────────────────────────────────────────────────────────┘│
│                                                                      │
│  [🔍 Explore Stocks]  [📚 Learn]  [🛒 Buy/Sell]                     │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

### 2.3. Age-Appropriate Language

| Standard | Kids Mode |
|----------|-----------|
| "Market capitalization" | "How big is this company" |
| "P/E ratio" | "Is it expensive compared to others?" |
| "Dividend yield" | "Money the company shares with you" |
| "Volatility" | "How much the price jumps around" |
| "Bull/Bear market" | "Happy times / Sad times for investors" |

---

## 3. USE CASES

### UC-FAM-001: Parent Setup Child Account

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-FAM-001 |
| **Name** | Setup Child Account |
| **Actor** | Parent |
| **Priority** | P0 |
| **Precondition** | Parent registered, verified |
| **Postcondition** | Child account created and linked |

**Main Flow:**
1. Parent navigate to "Add Child"
2. Parent enter child info (name, birth date)
3. System calculate age → determine role (CHILD/TEEN)
4. Parent configure limits (daily, per-trade)
5. Parent configure blacklist (optional)
6. System create child account (no broker, virtual only)
7. System link to parent's broker account
8. System generate child login credentials
9. System send welcome notification

---

### UC-FAM-002: Child Browse Stocks (Kids Mode)

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-FAM-002 |
| **Name** | Browse Stocks Kids Mode |
| **Actor** | Child |
| **Priority** | P0 |
| **Postcondition** | Stocks displayed in kid-friendly format |

**Main Flow:**
1. Child open app (auto-detect Kids Mode)
2. System show simplified stock list with categories
3. Child select category (Food 🍔, Games 🎮, Tech 💻)
4. System show stocks with icons, simple descriptions
5. Child tap stock for details
6. System show kid-friendly explanation
7. Optional: Mini quiz about the company (+XP)

---

### UC-FAM-003: Child Request Purchase (CHILD role)

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-FAM-003 |
| **Name** | Child Request Purchase |
| **Actor** | Child (7-12) |
| **Priority** | P0 |
| **Precondition** | Parent has sufficient buying power |
| **Postcondition** | Request sent to parent |

**Main Flow:**
1. Child select stock to buy
2. Child enter amount (simplified slider)
3. System validate:
   - Not in blacklist
   - Within per-trade limit
   - Within daily limit remaining
4. System show AI risk score + explanation for child
5. Child confirm request
6. System send request to parent
7. Parent receives push notification
8. Child sees "Waiting for Mom/Dad" status

---

### UC-FAM-004: Parent Approve/Reject Request

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-FAM-004 |
| **Name** | Parent Approve Request |
| **Actor** | Parent |
| **Priority** | P0 |
| **Precondition** | Pending request from child |
| **Postcondition** | Order executed or rejected |

**Main Flow:**
1. Parent receive notification
2. Parent open request details:
   - Stock info
   - Amount
   - AI risk assessment
   - Child's daily activity
3. Parent review AI recommendation
4. Parent approve/reject with optional comment
5. If approved:
   - System execute on parent's broker
   - System update child's virtual portfolio
   - System reward child (+XP, badge)
6. If rejected:
   - System notify child with reason
   - Educational moment: why rejected

---

### UC-FAM-005: Teen Direct Purchase (Within Limits)

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-FAM-005 |
| **Name** | Teen Direct Purchase |
| **Actor** | Teen (13-17) |
| **Priority** | P0 |
| **Precondition** | Within configured limits |
| **Postcondition** | Order executed automatically |

**Main Flow:**
1. Teen select stock
2. Teen enter amount
3. System validate:
   - Not blacklisted
   - Within per-trade limit
   - Within daily remaining
4. System calculate AI risk score
5. If low risk + within limits:
   - Auto-execute (no parent approval)
   - Notify parent (FYI only)
6. If high risk OR exceed limits:
   - Route to parent approval
7. Update teen's virtual portfolio

---

### UC-FAM-006: Configure Parental Controls

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-FAM-006 |
| **Name** | Configure Parental Controls |
| **Actor** | Parent |
| **Priority** | P0 |
| **Postcondition** | Controls updated |

**Main Flow:**
1. Parent open "Parental Controls" for child
2. Parent can configure:
   - Daily limit (default 1M VND)
   - Per-trade limit (default 500K VND)
   - Blacklist symbols
   - Whitelist only mode (optional)
   - Auto-approve threshold
   - Trading hours restriction
   - Notification preferences
3. System validate changes
4. System apply immediately
5. System notify child of changes (age-appropriate)

---

### UC-FAM-007: Gift Shares (Lì xì)

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-FAM-007 |
| **Name** | Gift Shares to Child |
| **Actor** | Parent/Grandparent |
| **Priority** | P1 |
| **Postcondition** | Shares transferred to child's virtual portfolio |

**Main Flow:**
1. Parent/grandparent select "Gift/Lì xì"
2. Select recipient child
3. Select symbol and quantity
4. Add festive message
5. Confirm with PIN
6. System transfer in ledger
7. Child receives animation + notification
8. Child sees shares in portfolio

---

### UC-FAM-008: View Child Activity

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-FAM-008 |
| **Name** | View Child Activity Dashboard |
| **Actor** | Parent |
| **Priority** | P0 |
| **Postcondition** | Activity displayed |

**Main Flow:**
1. Parent open "Kids Dashboard"
2. System show:
   - Child's portfolio summary
   - Recent requests/trades
   - Learning progress
   - XP and badges
   - Daily/weekly activity
   - Limit usage
3. Parent can view detailed history
4. Parent can export report

---

### UC-FAM-009: Complete Learning Module

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-FAM-009 |
| **Name** | Complete Learning Module |
| **Actor** | Child |
| **Priority** | P1 |
| **Postcondition** | XP earned, progress tracked |

**Main Flow:**
1. Child enter "Learn" section
2. System show available lessons:
   - "What is a stock?"
   - "How companies make money"
   - "Why prices go up and down"
3. Child select lesson
4. System present content (video, interactive)
5. Child complete quiz
6. System award XP based on score
7. System unlock next lesson
8. Parent notified of progress

---

## 4. DATA MODELS

### 4.1. ChildAccount

```python
@dataclass
class ChildAccount:
    """Child's account configuration"""
    
    id: str
    user_id: str                      # Child's user ID
    parent_id: str                    # Parent's user ID
    family_group_id: str              # FAMILY group
    
    # Age category
    birth_date: date
    age_category: AgeCategory         # CHILD (7-12) or TEEN (13-17)
    
    # Linked broker (parent's)
    parent_broker_account_id: str
    
    # Limits
    settings: ChildSettings
    
    # Gamification
    xp_total: int = 0
    level: int = 1
    badges: List[str] = field(default_factory=list)
    current_streak: int = 0
    longest_streak: int = 0
    
    # Activity
    today_spent: float = 0
    last_active: Optional[datetime] = None
    
    # Status
    status: AccountStatus             # ACTIVE, PAUSED, SUSPENDED
    
    created_at: datetime
```

### 4.2. ChildSettings (Parental Controls)

```python
@dataclass
class ChildSettings:
    """Parental control settings"""
    
    # Spending limits
    daily_limit: float = 1_000_000    # 1M VND
    per_trade_limit: float = 500_000  # 500K VND
    weekly_limit: Optional[float] = None
    monthly_limit: Optional[float] = None
    
    # Auto-approve (for TEEN only)
    auto_approve_enabled: bool = False
    auto_approve_threshold: float = 200_000  # Auto if < 200K
    auto_approve_risk_max: int = 30   # Auto if risk score < 30
    
    # Symbol restrictions
    blacklist_symbols: List[str] = field(default_factory=list)
    whitelist_only: bool = False
    whitelist_symbols: List[str] = field(default_factory=list)
    
    # Time restrictions
    trading_hours_enabled: bool = False
    trading_start_hour: int = 9       # 9 AM
    trading_end_hour: int = 15        # 3 PM
    
    # Notifications
    notify_parent_on_request: bool = True
    notify_parent_on_auto_trade: bool = True
    notify_parent_on_learning: bool = False
    
    # UI
    kids_mode_forced: bool = True     # Can't switch to adult UI
```

### 4.3. ChildRequest

```python
@dataclass
class ChildRequest:
    """Trade request from child"""
    
    id: str
    child_id: str
    parent_id: str
    group_id: str
    
    # Order details
    symbol: str
    side: OrderSide
    amount: float                     # VND amount
    estimated_quantity: int
    
    # Child's input
    reason: Optional[str]             # "I want to buy VNM because..."
    
    # AI assessment
    ai_risk_score: int                # 0-100
    ai_recommendation: AIRecommendation
    ai_explanation: str               # Kid-friendly explanation
    ai_explanation_parent: str        # Detailed for parent
    
    # Validation
    blacklist_check: bool             # Passed blacklist?
    limit_check: bool                 # Within limits?
    validation_errors: List[str]
    
    # Status
    status: RequestStatus
    parent_response: Optional[str]    # Approve/reject comment
    
    # Timing
    created_at: datetime
    responded_at: Optional[datetime]
    expires_at: datetime              # Auto-expire after 24h
    
    # If executed
    order_id: Optional[str]
```

### 4.4. LearningProgress

```python
@dataclass
class LearningProgress:
    """Child's learning progress"""
    
    user_id: str
    
    # Modules
    completed_modules: List[str]
    current_module: Optional[str]
    current_lesson: int
    
    # Quiz scores
    quiz_scores: Dict[str, int]       # module_id -> score
    
    # XP breakdown
    xp_from_learning: int
    xp_from_trading: int
    xp_from_streaks: int
    
    # Achievements
    achievements: List[Achievement]
```

### 4.5. Achievement/Badge

```python
@dataclass
class Achievement:
    """Gamification achievement"""
    
    id: str
    name: str
    description: str
    icon: str
    
    # Unlock criteria
    criteria_type: CriteriaType       # TRADE_COUNT, LEARNING, STREAK, etc
    criteria_value: int
    
    # Reward
    xp_reward: int
    
    # Status
    unlocked_at: Optional[datetime]
```

### 4.6. Enums

```python
class AgeCategory(str, Enum):
    CHILD = "CHILD"                   # 7-12
    TEEN = "TEEN"                     # 13-17

class AIRecommendation(str, Enum):
    APPROVE = "APPROVE"
    CAUTION = "CAUTION"
    REJECT = "REJECT"

class CriteriaType(str, Enum):
    TRADE_COUNT = "TRADE_COUNT"
    LEARNING_MODULES = "LEARNING_MODULES"
    STREAK_DAYS = "STREAK_DAYS"
    PORTFOLIO_VALUE = "PORTFOLIO_VALUE"
    QUIZ_PERFECT = "QUIZ_PERFECT"
    FIRST_TRADE = "FIRST_TRADE"
    FIRST_PROFIT = "FIRST_PROFIT"
```

---

## 5. API SPECIFICATIONS

### 5.1. POST /api/v1/family/children

**Parent thêm child**

**Request:**
```http
POST /api/v1/family/children
Authorization: Bearer {parent_token}
Content-Type: application/json

{
  "name": "Nguyen Van Con",
  "birth_date": "2015-05-10",
  "email": "concon@family.smartvest.vn",
  "settings": {
    "daily_limit": 500000,
    "per_trade_limit": 200000,
    "blacklist_symbols": ["SHB", "HQC"]
  }
}
```

**Response - Success (201):**
```json
{
  "success": true,
  "data": {
    "id": "child-uuid",
    "name": "Nguyen Van Con",
    "age": 9,
    "age_category": "CHILD",
    "email": "concon@family.smartvest.vn",
    "temp_password": "Welcome123!",
    "settings": {
      "daily_limit": 500000,
      "per_trade_limit": 200000,
      "auto_approve_enabled": false,
      "blacklist_symbols": ["SHB", "HQC"]
    },
    "family_group_id": "family-group-uuid",
    "status": "ACTIVE"
  },
  "message": "Child account created",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.2. GET /api/v1/family/children

**Parent lấy danh sách children**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "children": [
      {
        "id": "child-uuid",
        "name": "Nguyen Van Con",
        "age": 9,
        "age_category": "CHILD",
        "portfolio_value": 5000000,
        "today_spent": 200000,
        "daily_limit": 500000,
        "xp_total": 1250,
        "level": 5,
        "current_streak": 7,
        "pending_requests": 1,
        "last_active": "2025-12-22T08:30:00Z",
        "status": "ACTIVE"
      },
      {
        "id": "teen-uuid",
        "name": "Nguyen Van Lon",
        "age": 15,
        "age_category": "TEEN",
        "portfolio_value": 15000000,
        "today_spent": 500000,
        "daily_limit": 2000000,
        "xp_total": 5200,
        "level": 12,
        "current_streak": 30,
        "pending_requests": 0,
        "last_active": "2025-12-22T09:00:00Z",
        "status": "ACTIVE"
      }
    ],
    "total": 2
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.3. PUT /api/v1/family/children/{child_id}/settings

**Cập nhật parental controls**

**Request:**
```http
PUT /api/v1/family/children/child-uuid/settings
Authorization: Bearer {parent_token}
Content-Type: application/json

{
  "daily_limit": 1000000,
  "per_trade_limit": 300000,
  "auto_approve_enabled": true,
  "auto_approve_threshold": 100000,
  "auto_approve_risk_max": 25,
  "blacklist_symbols": ["SHB", "HQC", "OGC"],
  "trading_hours_enabled": true,
  "trading_start_hour": 9,
  "trading_end_hour": 12
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "child_id": "child-uuid",
    "settings": {
      "daily_limit": 1000000,
      "per_trade_limit": 300000,
      "auto_approve_enabled": true,
      "auto_approve_threshold": 100000,
      "auto_approve_risk_max": 25,
      "blacklist_symbols": ["SHB", "HQC", "OGC"],
      "trading_hours_enabled": true,
      "trading_start_hour": 9,
      "trading_end_hour": 12
    },
    "updated_at": "2025-12-22T10:00:00Z"
  },
  "message": "Settings updated",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.4. GET /api/v1/family/children/{child_id}/portfolio

**Lấy portfolio của child (Kids Mode format)**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "child_id": "child-uuid",
    "child_name": "Nguyen Van Con",
    "total_value": 5000000,
    "total_invested": 4500000,
    "total_profit": 500000,
    "total_profit_percent": 11.11,
    "today_change": 150000,
    "today_change_percent": 3,
    "positions": [
      {
        "symbol": "VNM",
        "company_name": "Vinamilk",
        "icon": "🥛",
        "category": "Food & Beverage",
        "quantity": 100,
        "current_price": 80000,
        "current_value": 8000000,
        "invested": 7800000,
        "profit": 200000,
        "profit_percent": 2.56,
        "trend": "UP",
        "trend_emoji": "📈",
        "simple_description": "Makes milk and yogurt that you drink!"
      },
      {
        "symbol": "FPT",
        "company_name": "FPT Corporation",
        "icon": "💻",
        "category": "Technology",
        "quantity": 50,
        "current_price": 90000,
        "current_value": 4500000,
        "invested": 4000000,
        "profit": 500000,
        "profit_percent": 12.5,
        "trend": "UP",
        "trend_emoji": "🚀",
        "simple_description": "Makes computers and games!"
      }
    ],
    "gamification": {
      "xp_total": 1250,
      "level": 5,
      "level_name": "Rising Star",
      "xp_to_next_level": 250,
      "current_streak": 7,
      "today_quests": [
        {"name": "Check portfolio", "xp": 10, "completed": true},
        {"name": "Learn about 1 company", "xp": 50, "completed": false}
      ],
      "recent_badges": [
        {"name": "7-Day Streak!", "icon": "🔥", "unlocked_at": "2025-12-22"}
      ]
    },
    "limits": {
      "daily_limit": 500000,
      "today_spent": 200000,
      "daily_remaining": 300000,
      "per_trade_limit": 200000
    }
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.5. GET /api/v1/family/children/{child_id}/activity

**Parent xem activity log của child**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "child_id": "child-uuid",
    "activities": [
      {
        "type": "TRADE_REQUEST",
        "timestamp": "2025-12-22T09:30:00Z",
        "details": {
          "symbol": "VNM",
          "side": "BUY",
          "amount": 200000,
          "status": "APPROVED",
          "parent_comment": "Good choice!"
        }
      },
      {
        "type": "LEARNING",
        "timestamp": "2025-12-22T08:00:00Z",
        "details": {
          "module": "What is a Stock?",
          "lesson": 3,
          "quiz_score": 80,
          "xp_earned": 40
        }
      },
      {
        "type": "LOGIN",
        "timestamp": "2025-12-22T07:55:00Z",
        "details": {
          "device": "iPhone",
          "location": "Ho Chi Minh City"
        }
      }
    ],
    "summary": {
      "total_logins_week": 7,
      "total_requests_week": 5,
      "approved_requests_week": 4,
      "rejected_requests_week": 1,
      "learning_time_week_mins": 45,
      "xp_earned_week": 350
    }
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.6. GET /api/v1/family/stocks/explore

**Explore stocks (Kids Mode)**

**Request:**
```http
GET /api/v1/family/stocks/explore?category=FOOD
Authorization: Bearer {child_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "categories": [
      {"id": "FOOD", "name": "Food & Drinks 🍔", "stock_count": 15},
      {"id": "TECH", "name": "Technology 💻", "stock_count": 20},
      {"id": "GAMES", "name": "Games & Fun 🎮", "stock_count": 8},
      {"id": "HEALTH", "name": "Health & Medicine 💊", "stock_count": 12},
      {"id": "RETAIL", "name": "Shopping 🛍️", "stock_count": 18}
    ],
    "stocks": [
      {
        "symbol": "VNM",
        "name": "Vinamilk",
        "icon": "🥛",
        "category": "FOOD",
        "current_price": 80000,
        "price_trend": "UP",
        "trend_emoji": "📈",
        "simple_description": "Makes the milk you drink every morning!",
        "fun_fact": "Vinamilk sells enough milk to fill 50 Olympic swimming pools every year!",
        "risk_level": "LOW",
        "risk_emoji": "🟢",
        "can_buy": true,
        "reason_if_not": null
      },
      {
        "symbol": "MSN",
        "name": "Masan",
        "icon": "🍜",
        "category": "FOOD",
        "current_price": 85000,
        "price_trend": "STABLE",
        "trend_emoji": "➡️",
        "simple_description": "Makes instant noodles and fish sauce!",
        "fun_fact": "Masan's Chin-Su is in millions of Vietnamese kitchens!",
        "risk_level": "MEDIUM",
        "risk_emoji": "🟡",
        "can_buy": true,
        "reason_if_not": null
      }
    ]
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.7. GET /api/v1/family/stocks/{symbol}/kids

**Stock detail (Kids Mode)**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "symbol": "VNM",
    "name": "Vinamilk",
    "icon": "🥛",
    "category": "Food & Drinks",
    "current_price": 80000,
    "price_change_today": 1500,
    "price_change_percent": 1.91,
    "trend": "UP",
    "trend_emoji": "📈",
    
    "simple_info": {
      "what_they_do": "Vinamilk makes milk, yogurt, and cheese. They have cows on farms and turn the milk into yummy products!",
      "why_people_buy": "People need milk every day, so this company makes money steadily.",
      "headquarters": "Ho Chi Minh City, Vietnam",
      "employees": "10,000+ people work here",
      "logo_url": "https://..."
    },
    
    "fun_facts": [
      "🐄 Vinamilk has over 13,000 cows!",
      "🏆 They won 'Best Milk Brand' award!",
      "🌏 They sell milk to 50+ countries!"
    ],
    
    "simple_chart": {
      "labels": ["Mon", "Tue", "Wed", "Thu", "Fri"],
      "values": [78500, 79000, 78000, 79500, 80000],
      "trend_description": "The price went UP this week! Good news! 🎉"
    },
    
    "risk_info": {
      "risk_level": "LOW",
      "risk_emoji": "🟢",
      "explanation": "This is a safe stock because people always need milk!"
    },
    
    "quiz": {
      "question": "What does Vinamilk make?",
      "options": ["Computers", "Milk and Yogurt", "Cars", "Phones"],
      "correct_index": 1,
      "xp_reward": 20
    },
    
    "can_buy": true,
    "max_amount": 200000,
    "reason_if_limited": "Your per-trade limit is 200,000 VND"
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.8. GET /api/v1/family/learning/modules

**List learning modules**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "modules": [
      {
        "id": "basics-1",
        "name": "What is Investing?",
        "description": "Learn why people invest money",
        "icon": "💰",
        "lessons_count": 5,
        "completed_lessons": 3,
        "xp_available": 100,
        "xp_earned": 60,
        "status": "IN_PROGRESS",
        "unlocked": true
      },
      {
        "id": "stocks-1",
        "name": "Understanding Stocks",
        "description": "What happens when you buy a stock",
        "icon": "📈",
        "lessons_count": 5,
        "completed_lessons": 0,
        "xp_available": 150,
        "xp_earned": 0,
        "status": "NOT_STARTED",
        "unlocked": true
      },
      {
        "id": "companies-1",
        "name": "How Companies Work",
        "description": "Learn how businesses make money",
        "icon": "🏢",
        "lessons_count": 6,
        "completed_lessons": 0,
        "xp_available": 180,
        "xp_earned": 0,
        "status": "LOCKED",
        "unlocked": false,
        "unlock_requirement": "Complete 'Understanding Stocks'"
      }
    ],
    "total_xp_available": 1500,
    "total_xp_earned": 60
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.9. GET /api/v1/family/gamification/leaderboard

**Family leaderboard**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "leaderboard": [
      {
        "rank": 1,
        "user_id": "teen-uuid",
        "name": "Nguyen Van Lon",
        "avatar": "🦸",
        "xp_total": 5200,
        "level": 12,
        "badges_count": 15,
        "is_me": false
      },
      {
        "rank": 2,
        "user_id": "child-uuid",
        "name": "Nguyen Van Con",
        "avatar": "🧒",
        "xp_total": 1250,
        "level": 5,
        "badges_count": 7,
        "is_me": true
      }
    ],
    "my_stats": {
      "rank": 2,
      "xp_total": 1250,
      "level": 5,
      "level_name": "Rising Star",
      "next_level_at": 1500,
      "badges": [
        {"name": "First Trade", "icon": "🎯"},
        {"name": "7-Day Streak", "icon": "🔥"},
        {"name": "Quiz Master", "icon": "🧠"}
      ]
    }
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

## 6. PARENTAL CONTROLS

### 6.1. Limit Types

| Limit | Default | Description |
|-------|---------|-------------|
| daily_limit | 1,000,000 VND | Max spend per day |
| per_trade_limit | 500,000 VND | Max per single trade |
| weekly_limit | null | Optional weekly cap |
| monthly_limit | null | Optional monthly cap |

### 6.2. Auto-Approve (TEEN only)

```python
def should_auto_approve(request: ChildRequest, settings: ChildSettings) -> bool:
    """Determine if teen request can auto-approve"""
    
    if not settings.auto_approve_enabled:
        return False
    
    if request.amount > settings.auto_approve_threshold:
        return False
    
    if request.ai_risk_score > settings.auto_approve_risk_max:
        return False
    
    if request.symbol in settings.blacklist_symbols:
        return False
    
    return True
```

### 6.3. Blacklist Categories

| Category | Examples | Description |
|----------|----------|-------------|
| PENNY_STOCKS | OGC, HQC | Stocks < 5000 VND |
| HIGH_VOLATILITY | AAA, KSB | High risk |
| CRYPTO_RELATED | N/A | Crypto-related companies |
| PARENT_CUSTOM | User defined | Parent's choice |

---

## 7. GAMIFICATION SYSTEM

### 7.1. XP Sources

| Action | XP | Frequency |
|--------|------|-----------|
| Daily login | 10 | Once/day |
| Complete lesson | 20-50 | Per lesson |
| Quiz 100% | 30 bonus | Per quiz |
| First trade | 100 | Once |
| First profit | 50 | Once |
| 7-day streak | 100 | Weekly bonus |
| 30-day streak | 500 | Monthly bonus |
| Refer friend | 200 | Per referral |

### 7.2. Level System

| Level | XP Required | Title |
|-------|-------------|-------|
| 1 | 0 | Beginner Investor |
| 5 | 500 | Rising Star |
| 10 | 2000 | Smart Saver |
| 15 | 5000 | Market Explorer |
| 20 | 10000 | Investment Pro |
| 25 | 20000 | Finance Master |

### 7.3. Badges

| Badge | Criteria | Icon |
|-------|----------|------|
| First Trade | Complete first trade | 🎯 |
| 7-Day Streak | Login 7 days in a row | 🔥 |
| Quiz Master | 5 perfect quizzes | 🧠 |
| Diversified | Own 5+ different stocks | 🌈 |
| First Profit | Sell with profit | 💰 |
| Learning Champion | Complete all basics | 🏆 |

---

## 8. EDUCATIONAL CONTENT

### 8.1. Module Structure

```
Module: What is Investing?
├── Lesson 1: What is money?
│   ├── Video (2 min)
│   ├── Interactive activity
│   └── Quiz (5 questions)
├── Lesson 2: Saving vs Investing
│   ├── Video (3 min)
│   ├── Game: Sort money activities
│   └── Quiz
├── Lesson 3: The magic of compound interest
│   ├── Video (3 min)
│   ├── Calculator tool
│   └── Quiz
└── Module Quiz (Final)
```

### 8.2. Content Types

| Type | Description | XP |
|------|-------------|-----|
| Video | Short animated video | 10 |
| Game | Interactive activity | 20 |
| Quiz | Multiple choice | 10-30 |
| Simulation | Virtual trading practice | 50 |

---

## 9. WORKFLOWS

### 9.1. Child Trade Request Flow (CHILD role)

```
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│  Child  │───►│ Select      │───►│ Enter       │───►│ Validate      │
│ (7-12)  │    │ Stock       │    │ Amount      │    │ Limits        │
└─────────┘    └─────────────┘    └─────────────┘    └───────────────┘
                                                              │
                                                              ▼
                                                     ┌───────────────┐
                                                     │ AI Risk       │
                                                     │ Assessment    │
                                                     └───────────────┘
                                                              │
                                                              ▼
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│ Parent  │◄───│ Push        │◄───│ Create      │◄───│ Request       │
│         │    │ Notification│    │ Request     │    │ Created       │
└─────────┘    └─────────────┘    └─────────────┘    └───────────────┘
     │
     │ Reviews
     ▼
┌─────────────────────────────────────────────────────────────────────┐
│                          DECISION                                    │
├──────────────────────────────┬──────────────────────────────────────┤
│         APPROVE              │              REJECT                   │
│             │                │                 │                     │
│             ▼                │                 ▼                     │
│    ┌───────────────┐         │        ┌───────────────┐             │
│    │ Execute on    │         │        │ Notify Child  │             │
│    │ Parent Broker │         │        │ (educational) │             │
│    └───────────────┘         │        └───────────────┘             │
│             │                │                                       │
│             ▼                │                                       │
│    ┌───────────────┐         │                                       │
│    │ Update Child  │         │                                       │
│    │ Virtual Ledger│         │                                       │
│    └───────────────┘         │                                       │
│             │                │                                       │
│             ▼                │                                       │
│    ┌───────────────┐         │                                       │
│    │ Award XP +    │         │                                       │
│    │ Notify Child  │         │                                       │
│    └───────────────┘         │                                       │
└──────────────────────────────┴──────────────────────────────────────┘
```

### 9.2. Teen Auto-Trade Flow

```
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│  Teen   │───►│ Select      │───►│ Enter       │───►│ Validate      │
│ (13-17) │    │ Stock       │    │ Amount      │    │ All checks    │
└─────────┘    └─────────────┘    └─────────────┘    └───────────────┘
                                                              │
                                                              ▼
                                                     ┌───────────────┐
                                                     │ Auto-approve  │
                                                     │ Check         │
                                                     └───────────────┘
                                                              │
                                          ┌───────────────────┴───────┐
                                          │                           │
                                   Auto-approved?               Not qualified
                                          │                           │
                                          ▼                           ▼
                                 ┌───────────────┐           ┌───────────────┐
                                 │ Execute       │           │ Route to      │
                                 │ Immediately   │           │ Parent        │
                                 └───────────────┘           │ Approval      │
                                          │                  └───────────────┘
                                          ▼
                                 ┌───────────────┐
                                 │ Notify Parent │
                                 │ (FYI only)    │
                                 └───────────────┘
```

---

## 10. BUSINESS RULES

### 10.1. Account Rules

| Rule ID | Description |
|---------|-------------|
| BR-FAM-001 | Child must be 7-17 years old |
| BR-FAM-002 | One parent can have max 5 children |
| BR-FAM-003 | Child cannot link own broker account |
| BR-FAM-004 | All child trades go through parent's broker |
| BR-FAM-005 | Parent must have ACTIVE broker to add child |

### 10.2. Trading Rules

| Rule ID | Description |
|---------|-------------|
| BR-FAM-010 | CHILD (7-12): ALL trades require approval |
| BR-FAM-011 | TEEN (13-17): Within limits = auto (if enabled) |
| BR-FAM-012 | Blacklisted symbols cannot be purchased |
| BR-FAM-013 | Whitelist mode: Only approved symbols |
| BR-FAM-014 | Trading hours restriction if enabled |

### 10.3. Limit Rules

| Rule ID | Description |
|---------|-------------|
| BR-FAM-020 | daily_spent resets at midnight |
| BR-FAM-021 | Amount > per_trade_limit → rejected |
| BR-FAM-022 | daily_spent + amount > daily_limit → rejected |
| BR-FAM-023 | Parent can increase limits anytime |
| BR-FAM-024 | Decrease limits takes effect next trade |

---

## 11. ERROR HANDLING

### 11.1. Error Codes

| Code | HTTP | Description |
|------|------|-------------|
| ERR_CHILD_AGE_INVALID | 400 | Child age not 7-17 |
| ERR_TOO_MANY_CHILDREN | 400 | Max 5 children reached |
| ERR_SYMBOL_BLACKLISTED | 400 | Symbol in blacklist |
| ERR_NOT_IN_WHITELIST | 400 | Symbol not in whitelist |
| ERR_PER_TRADE_LIMIT | 400 | Exceeds per-trade limit |
| ERR_DAILY_LIMIT | 400 | Exceeds daily limit |
| ERR_OUTSIDE_TRADING_HOURS | 400 | Outside allowed hours |
| ERR_REQUEST_EXPIRED | 400 | Request expired |
| ERR_NOT_PARENT | 403 | User not parent of child |

---

## 12. TEST CASES

### 12.1. Account Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-FAM-001 | Add child age 10 | CHILD category |
| TC-FAM-002 | Add child age 15 | TEEN category |
| TC-FAM-003 | Add child age 5 | Error: too young |
| TC-FAM-004 | Add child age 18 | Error: too old |
| TC-FAM-005 | Add 6th child | Error: max reached |

### 12.2. Trading Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-FAM-T001 | Child request within limits | Request created |
| TC-FAM-T002 | Child request blacklisted | Error |
| TC-FAM-T003 | Teen auto-approve within threshold | Order executed |
| TC-FAM-T004 | Teen exceed threshold | Routed to parent |
| TC-FAM-T005 | Parent approve | Order executed |
| TC-FAM-T006 | Parent reject | Child notified |

### 12.3. Limit Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-FAM-L001 | Amount > per-trade limit | Error |
| TC-FAM-L002 | Total > daily limit | Error |
| TC-FAM-L003 | Update limits | Applied |

---

*Document Version: 1.0 | Last Updated: 2025-12-22 | Status: Draft*
