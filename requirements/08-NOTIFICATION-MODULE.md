# MODULE 08: NOTIFICATION SYSTEM

| **Module** | Notification System |
| :--- | :--- |
| **Version** | 1.0 |
| **Status** | Draft |
| **Priority** | P1 - High |
| **Owner** | Backend + Mobile Team |

---

## 📋 MỤC LỤC

1. [Tổng quan Module](#1-tổng-quan-module)
2. [Notification Channels](#2-notification-channels)
3. [Use Cases](#3-use-cases)
4. [Data Models](#4-data-models)
5. [API Specifications](#5-api-specifications)
6. [Notification Types](#6-notification-types)
7. [Push Notification Flow](#7-push-notification-flow)
8. [Workflows](#8-workflows)
9. [Business Rules](#9-business-rules)
10. [Error Handling](#10-error-handling)
11. [Test Cases](#11-test-cases)

---

## 1. TỔNG QUAN MODULE

### 1.1. Mục đích
Module Notification xử lý tất cả các loại thông báo trong ứng dụng:
- Real-time updates (order status, price alerts)
- Engagement notifications (group activity, child requests)
- Marketing/educational content
- System announcements

### 1.2. Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                    NOTIFICATION ARCHITECTURE                         │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│   EVENT SOURCES                                                      │
│   ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                │
│   │   Order     │  │   Group     │  │   System    │                │
│   │   Events    │  │   Events    │  │   Events    │                │
│   └──────┬──────┘  └──────┬──────┘  └──────┬──────┘                │
│          │                │                │                        │
│          └────────────────┼────────────────┘                        │
│                           │                                          │
│                           ▼                                          │
│          ┌────────────────────────────────────┐                     │
│          │     NOTIFICATION SERVICE           │                     │
│          │  • Template rendering              │                     │
│          │  • User preference filtering       │                     │
│          │  • Rate limiting                   │                     │
│          │  • Scheduling                      │                     │
│          └────────────────┬───────────────────┘                     │
│                           │                                          │
│          ┌────────────────┼────────────────┐                        │
│          │                │                │                        │
│          ▼                ▼                ▼                        │
│   ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                │
│   │   Push      │  │   In-App    │  │   Email/    │                │
│   │   (FCM/APNS)│  │   (WebSocket)│  │   SMS      │                │
│   └─────────────┘  └─────────────┘  └─────────────┘                │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 2. NOTIFICATION CHANNELS

### 2.1. Channel Types

| Channel | Use Case | Latency | Cost |
|---------|----------|---------|------|
| **PUSH** | Time-sensitive alerts | < 5s | Free |
| **IN_APP** | App activity feed | Real-time | Free |
| **EMAIL** | Summaries, receipts | < 5 min | ~$0.001/email |
| **SMS** | Security, OTP | < 30s | ~$0.05/SMS |

### 2.2. Channel Priority by Notification Type

| Notification Type | Primary | Fallback |
|-------------------|---------|----------|
| Order filled | PUSH | IN_APP |
| Child request | PUSH + IN_APP | Email |
| Group proposal | PUSH | IN_APP |
| Security alert | PUSH + SMS | Email |
| Daily summary | EMAIL | IN_APP |
| Price alert | PUSH | IN_APP |

---

## 3. USE CASES

### UC-NTF-001: Send Order Status Update

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-NTF-001 |
| **Name** | Order Status Notification |
| **Actor** | System |
| **Priority** | P0 |
| **Trigger** | Order status changes |
| **Postcondition** | User notified |

**Main Flow:**
1. Order service updates order status
2. Order service publishes OrderStatusChanged event
3. Notification service receives event
4. Service checks user preferences
5. Service renders notification template
6. Service sends via preferred channels
7. Service logs delivery status

---

### UC-NTF-002: Child Trade Request (Parent)

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-NTF-002 |
| **Name** | Child Request Notification |
| **Actor** | System |
| **Priority** | P0 |
| **Trigger** | Child submits trade request |
| **Postcondition** | Parent notified immediately |

**Main Flow:**
1. Child submits trade request
2. System creates notification for parent
3. System sends PUSH immediately (high priority)
4. System sends IN_APP notification
5. If no response in 1 hour, send reminder
6. If no response in 12 hours, send email

---

### UC-NTF-003: Group Proposal Vote

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-NTF-003 |
| **Name** | Proposal Vote Notification |
| **Actor** | System |
| **Priority** | P0 |
| **Trigger** | New proposal or vote deadline |
| **Postcondition** | All members notified |

---

### UC-NTF-004: Price Alert

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-NTF-004 |
| **Name** | Price Alert Notification |
| **Actor** | System |
| **Priority** | P1 |
| **Trigger** | Stock reaches target price |
| **Postcondition** | User notified |

---

### UC-NTF-005: Daily Portfolio Summary

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-NTF-005 |
| **Name** | Daily Summary Email |
| **Actor** | System |
| **Priority** | P2 |
| **Trigger** | Market close (3:00 PM) |
| **Postcondition** | Email sent |

---

### UC-NTF-006: Manage Preferences

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-NTF-006 |
| **Name** | Update Notification Preferences |
| **Actor** | User |
| **Priority** | P1 |
| **Postcondition** | Preferences updated |

---

## 4. DATA MODELS

### 4.1. Notification Entity

```python
@dataclass
class Notification:
    """Single notification"""
    
    id: str
    user_id: str
    
    # Type
    type: NotificationType            # ORDER_UPDATE, GROUP_PROPOSAL, etc
    category: NotificationCategory    # TRADING, GROUP, FAMILY, SYSTEM
    priority: NotificationPriority    # HIGH, NORMAL, LOW
    
    # Content
    title: str
    body: str
    data: Dict[str, Any]              # Additional structured data
    
    # Action
    action_type: Optional[ActionType]  # OPEN_ORDER, OPEN_GROUP, etc
    action_id: Optional[str]           # Target entity ID
    
    # Channels
    channels: List[NotificationChannel]  # PUSH, IN_APP, EMAIL, SMS
    
    # Status per channel
    delivery_status: Dict[str, DeliveryStatus]
    
    # Timestamps
    created_at: datetime
    scheduled_at: Optional[datetime]   # For scheduled notifications
    sent_at: Optional[datetime]
    read_at: Optional[datetime]
    
    # Expiry
    expires_at: Optional[datetime]
```

### 4.2. NotificationPreferences

```python
@dataclass
class NotificationPreferences:
    """User's notification preferences"""
    
    user_id: str
    
    # Global settings
    push_enabled: bool = True
    email_enabled: bool = True
    sms_enabled: bool = False
    quiet_hours_enabled: bool = False
    quiet_hours_start: int = 22       # 10 PM
    quiet_hours_end: int = 7          # 7 AM
    
    # Per-category settings
    category_settings: Dict[str, CategorySetting]
    
    # Per-type overrides
    type_settings: Dict[str, bool]    # type -> enabled
    
    # Price alerts
    price_alerts: List[PriceAlert]
    
    updated_at: datetime
```

### 4.3. CategorySetting

```python
@dataclass
class CategorySetting:
    """Settings for a notification category"""
    
    category: NotificationCategory
    enabled: bool = True
    
    push: bool = True
    in_app: bool = True
    email: bool = True
    sms: bool = False
    
    # Frequency
    frequency: NotificationFrequency  # INSTANT, BATCHED, DAILY
```

### 4.4. PriceAlert

```python
@dataclass
class PriceAlert:
    """User-defined price alert"""
    
    id: str
    user_id: str
    
    symbol: str
    condition: AlertCondition         # ABOVE, BELOW, CHANGE_PERCENT
    target_value: float
    
    # Status
    active: bool = True
    triggered: bool = False
    triggered_at: Optional[datetime]
    
    # Recurrence
    one_time: bool = True             # Auto-deactivate after trigger
    
    created_at: datetime
```

### 4.5. DeviceToken

```python
@dataclass
class DeviceToken:
    """Push notification device token"""
    
    id: str
    user_id: str
    
    token: str
    platform: Platform                # IOS, ANDROID
    device_id: str
    device_name: Optional[str]
    
    # Status
    active: bool = True
    last_used: datetime
    
    created_at: datetime
```

### 4.6. Enums

```python
class NotificationType(str, Enum):
    # Trading
    ORDER_SUBMITTED = "ORDER_SUBMITTED"
    ORDER_FILLED = "ORDER_FILLED"
    ORDER_PARTIAL = "ORDER_PARTIAL"
    ORDER_CANCELLED = "ORDER_CANCELLED"
    ORDER_REJECTED = "ORDER_REJECTED"
    
    # Group
    GROUP_PROPOSAL_NEW = "GROUP_PROPOSAL_NEW"
    GROUP_PROPOSAL_VOTE = "GROUP_PROPOSAL_VOTE"
    GROUP_PROPOSAL_APPROVED = "GROUP_PROPOSAL_APPROVED"
    GROUP_PROPOSAL_REJECTED = "GROUP_PROPOSAL_REJECTED"
    GROUP_MEMBER_JOINED = "GROUP_MEMBER_JOINED"
    GROUP_MEMBER_LEFT = "GROUP_MEMBER_LEFT"
    
    # Family
    CHILD_REQUEST_NEW = "CHILD_REQUEST_NEW"
    CHILD_REQUEST_APPROVED = "CHILD_REQUEST_APPROVED"
    CHILD_REQUEST_REJECTED = "CHILD_REQUEST_REJECTED"
    CHILD_REQUEST_REMINDER = "CHILD_REQUEST_REMINDER"
    CHILD_ACHIEVEMENT = "CHILD_ACHIEVEMENT"
    
    # Market
    PRICE_ALERT = "PRICE_ALERT"
    MARKET_OPEN = "MARKET_OPEN"
    MARKET_CLOSE = "MARKET_CLOSE"
    
    # System
    SECURITY_ALERT = "SECURITY_ALERT"
    BROKER_DISCONNECTED = "BROKER_DISCONNECTED"
    SYSTEM_MAINTENANCE = "SYSTEM_MAINTENANCE"
    
    # Engagement
    DAILY_SUMMARY = "DAILY_SUMMARY"
    WEEKLY_REPORT = "WEEKLY_REPORT"
    EDUCATIONAL_TIP = "EDUCATIONAL_TIP"

class NotificationCategory(str, Enum):
    TRADING = "TRADING"
    GROUP = "GROUP"
    FAMILY = "FAMILY"
    MARKET = "MARKET"
    SYSTEM = "SYSTEM"
    ENGAGEMENT = "ENGAGEMENT"

class NotificationPriority(str, Enum):
    HIGH = "HIGH"         # Bypass quiet hours
    NORMAL = "NORMAL"     # Respect preferences
    LOW = "LOW"           # Can be batched

class NotificationChannel(str, Enum):
    PUSH = "PUSH"
    IN_APP = "IN_APP"
    EMAIL = "EMAIL"
    SMS = "SMS"

class DeliveryStatus(str, Enum):
    PENDING = "PENDING"
    SENT = "SENT"
    DELIVERED = "DELIVERED"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"   # User disabled this channel

class AlertCondition(str, Enum):
    ABOVE = "ABOVE"
    BELOW = "BELOW"
    CHANGE_PERCENT_UP = "CHANGE_PERCENT_UP"
    CHANGE_PERCENT_DOWN = "CHANGE_PERCENT_DOWN"
```

---

## 5. API SPECIFICATIONS

### 5.1. GET /api/v1/notifications

**Lấy notifications của user**

**Request:**
```http
GET /api/v1/notifications?unread_only=true&category=TRADING&limit=50
Authorization: Bearer {access_token}
```

**Query Parameters:**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| unread_only | bool | false | Only unread |
| category | enum | all | Filter by category |
| type | enum | all | Filter by type |
| from_date | date | 30 days ago | Start date |
| limit | int | 50 | Max results |
| cursor | string | null | Pagination |

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "notifications": [
      {
        "id": "notif-uuid-1",
        "type": "ORDER_FILLED",
        "category": "TRADING",
        "priority": "NORMAL",
        "title": "Order Filled! 🎉",
        "body": "Your order to buy 100 VNM shares has been filled at 78,000 VND",
        "data": {
          "order_id": "order-uuid",
          "symbol": "VNM",
          "quantity": 100,
          "price": 78000
        },
        "action": {
          "type": "OPEN_ORDER",
          "id": "order-uuid"
        },
        "read": false,
        "created_at": "2025-12-22T10:05:00Z"
      },
      {
        "id": "notif-uuid-2",
        "type": "CHILD_REQUEST_NEW",
        "category": "FAMILY",
        "priority": "HIGH",
        "title": "Nguyen Van Con wants to buy VNM",
        "body": "Your child requested to buy 200,000 VND worth of VNM. Tap to review.",
        "data": {
          "request_id": "request-uuid",
          "child_name": "Nguyen Van Con",
          "symbol": "VNM",
          "amount": 200000,
          "ai_recommendation": "APPROVE"
        },
        "action": {
          "type": "OPEN_CHILD_REQUEST",
          "id": "request-uuid"
        },
        "read": true,
        "created_at": "2025-12-22T09:30:00Z"
      }
    ],
    "unread_count": 5,
    "total": 23,
    "next_cursor": "cursor-xxx"
  },
  "timestamp": "2025-12-22T10:10:00Z"
}
```

---

### 5.2. POST /api/v1/notifications/{notification_id}/read

**Mark notification as read**

**Request:**
```http
POST /api/v1/notifications/notif-uuid/read
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "id": "notif-uuid",
    "read": true,
    "read_at": "2025-12-22T10:10:00Z"
  },
  "timestamp": "2025-12-22T10:10:00Z"
}
```

---

### 5.3. POST /api/v1/notifications/read-all

**Mark all as read**

**Request:**
```http
POST /api/v1/notifications/read-all
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "category": "TRADING"  // Optional: only mark this category
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "marked_count": 15
  },
  "message": "15 notifications marked as read",
  "timestamp": "2025-12-22T10:10:00Z"
}
```

---

### 5.4. DELETE /api/v1/notifications/{notification_id}

**Delete notification**

**Response - Success (200):**
```json
{
  "success": true,
  "message": "Notification deleted",
  "timestamp": "2025-12-22T10:10:00Z"
}
```

---

### 5.5. GET /api/v1/notifications/preferences

**Lấy notification preferences**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "push_enabled": true,
    "email_enabled": true,
    "sms_enabled": false,
    "quiet_hours": {
      "enabled": true,
      "start": "22:00",
      "end": "07:00"
    },
    "categories": {
      "TRADING": {
        "enabled": true,
        "push": true,
        "email": true,
        "in_app": true
      },
      "GROUP": {
        "enabled": true,
        "push": true,
        "email": false,
        "in_app": true
      },
      "FAMILY": {
        "enabled": true,
        "push": true,
        "email": true,
        "in_app": true
      },
      "MARKET": {
        "enabled": true,
        "push": true,
        "email": false,
        "in_app": true
      },
      "ENGAGEMENT": {
        "enabled": true,
        "push": false,
        "email": true,
        "in_app": true
      }
    }
  },
  "timestamp": "2025-12-22T10:10:00Z"
}
```

---

### 5.6. PUT /api/v1/notifications/preferences

**Update preferences**

**Request:**
```http
PUT /api/v1/notifications/preferences
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "push_enabled": true,
  "email_enabled": true,
  "quiet_hours": {
    "enabled": true,
    "start": "23:00",
    "end": "08:00"
  },
  "categories": {
    "ENGAGEMENT": {
      "enabled": false,
      "push": false,
      "email": false
    }
  }
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "updated_at": "2025-12-22T10:10:00Z"
  },
  "message": "Preferences updated",
  "timestamp": "2025-12-22T10:10:00Z"
}
```

---

### 5.7. POST /api/v1/notifications/devices

**Register device for push**

**Request:**
```http
POST /api/v1/notifications/devices
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "token": "fcm-token-xxx",
  "platform": "ANDROID",
  "device_id": "device-uuid",
  "device_name": "Samsung Galaxy S21"
}
```

**Response - Success (201):**
```json
{
  "success": true,
  "data": {
    "id": "device-token-uuid",
    "token": "fcm-token-xxx",
    "platform": "ANDROID",
    "device_name": "Samsung Galaxy S21"
  },
  "message": "Device registered",
  "timestamp": "2025-12-22T10:10:00Z"
}
```

---

### 5.8. DELETE /api/v1/notifications/devices/{device_id}

**Unregister device**

**Response - Success (200):**
```json
{
  "success": true,
  "message": "Device unregistered",
  "timestamp": "2025-12-22T10:10:00Z"
}
```

---

### 5.9. POST /api/v1/notifications/price-alerts

**Create price alert**

**Request:**
```http
POST /api/v1/notifications/price-alerts
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "symbol": "VNM",
  "condition": "ABOVE",
  "target_value": 85000,
  "one_time": true
}
```

**Response - Success (201):**
```json
{
  "success": true,
  "data": {
    "id": "alert-uuid",
    "symbol": "VNM",
    "company_name": "Vietnam Dairy Products",
    "current_price": 80000,
    "condition": "ABOVE",
    "target_value": 85000,
    "percent_away": 6.25,
    "active": true,
    "one_time": true
  },
  "message": "Price alert created",
  "timestamp": "2025-12-22T10:10:00Z"
}
```

---

### 5.10. GET /api/v1/notifications/price-alerts

**List price alerts**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "alerts": [
      {
        "id": "alert-uuid-1",
        "symbol": "VNM",
        "company_name": "Vietnam Dairy Products",
        "current_price": 80000,
        "condition": "ABOVE",
        "target_value": 85000,
        "percent_away": 6.25,
        "active": true,
        "triggered": false
      },
      {
        "id": "alert-uuid-2",
        "symbol": "HPG",
        "company_name": "Hoa Phat Group",
        "current_price": 32000,
        "condition": "BELOW",
        "target_value": 30000,
        "percent_away": 6.25,
        "active": true,
        "triggered": false
      }
    ],
    "active_count": 2,
    "max_allowed": 20
  },
  "timestamp": "2025-12-22T10:10:00Z"
}
```

---

### 5.11. DELETE /api/v1/notifications/price-alerts/{alert_id}

**Delete price alert**

**Response - Success (200):**
```json
{
  "success": true,
  "message": "Price alert deleted",
  "timestamp": "2025-12-22T10:10:00Z"
}
```

---

## 6. NOTIFICATION TYPES

### 6.1. Trading Notifications

| Type | Title | Body | Priority |
|------|-------|------|----------|
| ORDER_SUBMITTED | Order Submitted | Your order to {side} {qty} {symbol} has been submitted | NORMAL |
| ORDER_FILLED | Order Filled! 🎉 | Your order to {side} {qty} {symbol} filled at {price} | HIGH |
| ORDER_PARTIAL | Partial Fill | {filled_qty}/{total_qty} {symbol} filled at {price} | NORMAL |
| ORDER_CANCELLED | Order Cancelled | Your {symbol} order has been cancelled | NORMAL |
| ORDER_REJECTED | Order Rejected ⚠️ | Your {symbol} order was rejected: {reason} | HIGH |

### 6.2. Group Notifications

| Type | Title | Body | Priority |
|------|-------|------|----------|
| GROUP_PROPOSAL_NEW | New Proposal 📢 | {user} proposes to {side} {symbol} in {group}. Vote now! | HIGH |
| GROUP_PROPOSAL_VOTE | Vote Update | {approved}/{total} members have voted | NORMAL |
| GROUP_PROPOSAL_APPROVED | Proposal Approved ✅ | {group}'s proposal to {side} {symbol} approved! | HIGH |
| GROUP_PROPOSAL_REJECTED | Proposal Rejected ❌ | {group}'s proposal was rejected | NORMAL |
| GROUP_MEMBER_JOINED | Welcome New Member! | {user} has joined {group} | LOW |

### 6.3. Family Notifications

| Type | Title | Body | Priority |
|------|-------|------|----------|
| CHILD_REQUEST_NEW | {child} wants to invest 🙋 | Review {child}'s request to buy {symbol} ({amount}) | HIGH |
| CHILD_REQUEST_APPROVED | Request Approved! 🎉 | Great news! Dad approved your {symbol} purchase | HIGH |
| CHILD_REQUEST_REJECTED | Request Not Approved | {symbol} request wasn't approved. {reason} | NORMAL |
| CHILD_ACHIEVEMENT | Achievement Unlocked! 🏆 | {child} earned the "{badge}" badge! | LOW |

### 6.4. Market Notifications

| Type | Title | Body | Priority |
|------|-------|------|----------|
| PRICE_ALERT | Price Alert: {symbol} | {symbol} is now {condition} {price} | HIGH |
| MARKET_OPEN | Market Open 🔔 | Trading session started. Good luck! | LOW |
| MARKET_CLOSE | Market Closed | Today's session has ended. Check your summary! | LOW |

---

## 7. PUSH NOTIFICATION FLOW

### 7.1. FCM (Android) Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                       FCM PUSH FLOW                                  │
└─────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│  1. EVENT TRIGGERED                                                  │
│     Order filled / Child request / etc                               │
└─────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│  2. NOTIFICATION SERVICE                                             │
│     • Check user preferences                                         │
│     • Check quiet hours                                              │
│     • Render template                                                │
│     • Get user device tokens                                         │
└─────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│  3. SEND TO FCM                                                      │
│     POST https://fcm.googleapis.com/v1/projects/*/messages:send     │
│     {                                                                │
│       "message": {                                                   │
│         "token": "device-token",                                     │
│         "notification": {"title": "...", "body": "..."},            │
│         "data": {"type": "ORDER_FILLED", "order_id": "..."},        │
│         "android": {"priority": "high"}                             │
│       }                                                              │
│     }                                                                │
└─────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│  4. DEVICE RECEIVES                                                  │
│     • Display notification                                           │
│     • User taps → Open app to specific screen                       │
└─────────────────────────────────────────────────────────────────────┘
```

### 7.2. APNS (iOS) Flow

Similar to FCM but uses Apple's APNS service with JWT authentication.

### 7.3. WebSocket (In-App)

```python
# WebSocket message format
{
    "type": "notification",
    "data": {
        "id": "notif-uuid",
        "type": "ORDER_FILLED",
        "title": "Order Filled!",
        "body": "...",
        "action": {
            "type": "OPEN_ORDER",
            "id": "order-uuid"
        }
    }
}
```

---

## 8. WORKFLOWS

### 8.1. Order Notification Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                    ORDER → NOTIFICATION FLOW                         │
└─────────────────────────────────────────────────────────────────────┘

ORDER_SERVICE                      NOTIFICATION_SERVICE
     │                                      │
     │  OrderFilledEvent                    │
     │─────────────────────────────────────►│
     │  {order_id, user_id, symbol,         │
     │   quantity, price}                   │
     │                                      │
     │                                      │ 1. Get user preferences
     │                                      │ 2. Check if TRADING enabled
     │                                      │ 3. Check quiet hours
     │                                      │ 4. Get device tokens
     │                                      │
     │                                      │─────┐
     │                                      │     │ Push to FCM/APNS
     │                                      │◄────┘
     │                                      │
     │                                      │─────┐
     │                                      │     │ WebSocket broadcast
     │                                      │◄────┘
     │                                      │
     │                                      │─────┐
     │                                      │     │ Save to IN_APP feed
     │                                      │◄────┘
     │                                      │
     │  NotificationSent                    │
     │◄─────────────────────────────────────│
```

### 8.2. Child Request Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│              CHILD REQUEST → PARENT NOTIFICATION                     │
└─────────────────────────────────────────────────────────────────────┘

CHILD                FAMILY_SERVICE              NOTIFICATION
  │                        │                          │
  │ Create Request         │                          │
  │───────────────────────►│                          │
  │                        │                          │
  │                        │ ChildRequestCreated      │
  │                        │─────────────────────────►│
  │                        │                          │
  │                        │                          │ HIGH priority
  │                        │                          │ Bypass quiet hrs
  │                        │                          │
  │                        │                          │─────┐
  │                        │                          │     │ Push to parent
  │                        │                          │◄────┘ (immediate)
  │                        │                          │
  │                        │                          │─────┐
  │                        │                          │     │ Schedule reminder
  │                        │                          │◄────┘ (1h if no response)
  │                        │                          │
  │                        │                          │─────┐
  │                        │                          │     │ Schedule email
  │                        │                          │◄────┘ (12h if no response)
```

---

## 9. BUSINESS RULES

### 9.1. Delivery Rules

| Rule ID | Description |
|---------|-------------|
| BR-NTF-001 | HIGH priority bypasses quiet hours |
| BR-NTF-002 | Security alerts always sent via SMS |
| BR-NTF-003 | Respect user's channel preferences |
| BR-NTF-004 | Batch LOW priority notifications |
| BR-NTF-005 | Max 20 price alerts per user |

### 9.2. Rate Limiting

| Rule ID | Description |
|---------|-------------|
| BR-NTF-010 | Max 50 push notifications per day per user |
| BR-NTF-011 | Max 5 email per day per user (except security) |
| BR-NTF-012 | Max 2 SMS per day per user (except security) |
| BR-NTF-013 | Cooldown 5 mins between same-type notifications |

### 9.3. Quiet Hours

| Rule ID | Description |
|---------|-------------|
| BR-NTF-020 | Default quiet hours: 10 PM - 7 AM |
| BR-NTF-021 | Only HIGH priority bypasses quiet hours |
| BR-NTF-022 | Queued notifications sent at quiet hours end |

---

## 10. ERROR HANDLING

### 10.1. Error Codes

| Code | HTTP | Description |
|------|------|-------------|
| ERR_NOTIFICATION_NOT_FOUND | 404 | Notification không tồn tại |
| ERR_DEVICE_INVALID_TOKEN | 400 | Token không hợp lệ |
| ERR_ALERT_LIMIT_REACHED | 400 | Đã đạt max price alerts |
| ERR_ALERT_DUPLICATE | 400 | Alert đã tồn tại |
| ERR_PUSH_DISABLED | 400 | Push đã bị tắt |

### 10.2. Retry Logic

| Failure Type | Retry | Max Attempts |
|--------------|-------|--------------|
| FCM timeout | Yes | 3 |
| Invalid token | No | - |
| Rate limited | Yes (backoff) | 5 |
| Server error | Yes | 3 |

---

## 11. TEST CASES

### 11.1. Delivery Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-NTF-001 | Send order filled notification | Push + In-app delivered |
| TC-NTF-002 | Send during quiet hours (NORMAL) | Queued |
| TC-NTF-003 | Send during quiet hours (HIGH) | Delivered immediately |
| TC-NTF-004 | Send with push disabled | Only in-app |

### 11.2. Preference Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-NTF-P001 | Disable TRADING category | No trading notifications |
| TC-NTF-P002 | Disable email channel | No emails |
| TC-NTF-P003 | Update quiet hours | Applied immediately |

### 11.3. Price Alert Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-NTF-A001 | Create ABOVE alert | Alert active |
| TC-NTF-A002 | Price reaches target | Alert triggered |
| TC-NTF-A003 | One-time alert triggered | Auto-deactivated |
| TC-NTF-A004 | Create 21st alert | Error: limit |

---

*Document Version: 1.0 | Last Updated: 2025-12-22 | Status: Draft*
