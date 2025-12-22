# MODULE 02: USER MANAGEMENT

| **Module** | User Management |
| :--- | :--- |
| **Version** | 1.0 |
| **Status** | Draft |
| **Priority** | P0 - Critical |
| **Owner** | Backend Team |

---

## 📋 MỤC LỤC

1. [Tổng quan Module](#1-tổng-quan-module)
2. [Use Cases](#2-use-cases)
3. [Data Models](#3-data-models)
4. [API Specifications](#4-api-specifications)
5. [Workflows](#5-workflows)
6. [Business Rules](#6-business-rules)
7. [Error Handling](#7-error-handling)
8. [Test Cases](#8-test-cases)
9. [Dependencies](#9-dependencies)

---

## 1. TỔNG QUAN MODULE

### 1.1. Mục đích
Module User Management chịu trách nhiệm:
- Quản lý thông tin profile người dùng
- Quản lý mối quan hệ Parent-Child
- Xử lý user settings và preferences
- Quản lý account status lifecycle

### 1.2. Phạm vi
- User profile CRUD operations
- Parent-child relationship management
- User preferences & settings
- Account deactivation/reactivation
- Soft delete & account recovery
- User search & discovery

### 1.3. User Roles

| Role | Description | Permissions |
|------|-------------|-------------|
| **ADULT** | Regular adult user | Full access to own data, can create groups |
| **PARENT** | Adult with children | All ADULT + manage children accounts |
| **CHILD** | Minor (7-17 years) | Limited, requires parent approval |
| **ADMIN** | System administrator | Full system access |

### 1.4. Account Status Lifecycle

```
                    ┌──────────────────┐
                    │ PENDING_         │
     Register ─────►│ VERIFICATION     │
                    └────────┬─────────┘
                             │ Verify Email
                             ▼
                    ┌──────────────────┐
           ┌───────│     ACTIVE       │◄───────┐
           │       └────────┬─────────┘        │
           │                │                  │
    Reactivate              │ Suspend/Ban    Reactivate
           │                ▼                  │
           │       ┌──────────────────┐        │
           └───────│    SUSPENDED     │────────┘
                   └────────┬─────────┘
                            │ Soft Delete
                            ▼
                   ┌──────────────────┐
                   │    INACTIVE      │
                   │   (Soft Deleted) │
                   └──────────────────┘
```

---

## 2. USE CASES

### UC-USER-001: Xem Profile

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-USER-001 |
| **Name** | View User Profile |
| **Actor** | User |
| **Priority** | P0 |
| **Precondition** | User đã đăng nhập |
| **Postcondition** | Profile data được hiển thị |

**Main Flow:**
1. User request profile data
2. System validate user authorization
3. System retrieve profile from database
4. System return profile data

---

### UC-USER-002: Cập nhật Profile

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-USER-002 |
| **Name** | Update User Profile |
| **Actor** | User |
| **Priority** | P0 |
| **Precondition** | User đã đăng nhập, account ACTIVE |
| **Postcondition** | Profile được cập nhật |

**Main Flow:**
1. User submit profile update request
2. System validate input data
3. System validate user có quyền edit
4. System update profile
5. System return updated profile

**Editable Fields:**
- full_name
- phone
- date_of_birth
- avatar_url
- bio
- notification_preferences

---

### UC-USER-003: Tạo tài khoản con (Child)

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-USER-003 |
| **Name** | Create Child Account |
| **Actor** | Parent |
| **Priority** | P0 |
| **Precondition** | User role = PARENT hoặc ADULT |
| **Postcondition** | Child account được tạo, liên kết với parent |

**Main Flow:**
1. Parent nhập thông tin con
2. System validate parent có quyền tạo child
3. System validate child's date_of_birth (7-17 tuổi)
4. System tạo child account với role = CHILD
5. System liên kết child với parent
6. System promote parent role → PARENT (nếu chưa)
7. System return child profile

**Validation:**
- Child phải 7-17 tuổi
- Một parent có thể có tối đa 5 children
- Email là optional cho child (dùng auto-generated)

---

### UC-USER-004: Quản lý Children

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-USER-004 |
| **Name** | Manage Children |
| **Actor** | Parent |
| **Priority** | P0 |
| **Precondition** | User role = PARENT |
| **Postcondition** | Child settings được cập nhật |

**Main Flow:**
1. Parent view list of children
2. Parent select child to manage
3. Parent update child settings (limits, restrictions)
4. System validate changes
5. System apply changes

**Manageable Settings:**
- Daily investment limit
- Login allowed hours
- Blacklist symbols
- Notification settings

---

### UC-USER-005: Soft Delete Account

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-USER-005 |
| **Name** | Deactivate/Delete Account |
| **Actor** | User |
| **Priority** | P1 |
| **Precondition** | User đã đăng nhập |
| **Postcondition** | Account status → INACTIVE |

**Main Flow:**
1. User request account deletion
2. System validate password
3. System check for blocking conditions
4. System soft delete (status → INACTIVE)
5. System schedule data retention (30 days)
6. System send confirmation email

**Blocking Conditions:**
- Có pending orders
- Có positive virtual positions
- Là owner của active groups
- Children chưa được chuyển cho parent khác

---

### UC-USER-006: Khôi phục Account

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-USER-006 |
| **Name** | Recover Deleted Account |
| **Actor** | Former User |
| **Priority** | P1 |
| **Precondition** | Account INACTIVE và trong 30 ngày retention |
| **Postcondition** | Account ACTIVE trở lại |

**Main Flow:**
1. User login với credentials cũ
2. System detect account INACTIVE
3. System prompt "Recover account?"
4. User confirm recovery
5. System reactivate account
6. System return success

---

### UC-USER-007: User Settings

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-USER-007 |
| **Name** | Manage User Settings |
| **Actor** | User |
| **Priority** | P1 |
| **Precondition** | User đã đăng nhập |
| **Postcondition** | Settings được lưu |

**Settings Categories:**
- Notification preferences
- Privacy settings
- Display preferences
- Language & locale
- Security settings

---

### UC-USER-008: Search Users

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-USER-008 |
| **Name** | Search/Discover Users |
| **Actor** | User |
| **Priority** | P2 |
| **Precondition** | User đã đăng nhập |
| **Postcondition** | Search results returned |

**Search Criteria:**
- Email (exact)
- Phone (exact)
- Full name (partial match)
- User ID (exact)

**Privacy Rules:**
- Chỉ search được users có discoverable = true
- Child accounts không discoverable

---

## 3. DATA MODELS

### 3.1. User Entity

```python
class User(AggregateRoot):
    """User aggregate root"""
    
    # Identity
    id: str                          # UUID
    email: Email                     # Value Object
    phone: Optional[PhoneNumber]     # Value Object
    
    # Profile
    full_name: str                   # 2-100 chars
    date_of_birth: Optional[datetime]
    avatar_url: Optional[str]
    bio: Optional[str]               # Max 500 chars
    
    # Role & Status
    role: UserRole                   # ADULT, PARENT, CHILD, ADMIN
    status: AccountStatus            # ACTIVE, INACTIVE, SUSPENDED, PENDING_VERIFICATION
    
    # Relationships
    parent_id: Optional[str]         # For CHILD accounts
    children_ids: List[str]          # For PARENT accounts
    
    # Linked Accounts
    broker_account_ids: List[str]    # Linked broker accounts
    group_ids: List[str]             # Groups user belongs to
    
    # Metadata
    created_at: datetime
    updated_at: datetime
    last_login_at: Optional[datetime]
    deleted_at: Optional[datetime]   # For soft delete
```

### 3.2. User Settings

```python
class UserSettings:
    """User preferences and settings"""
    
    user_id: str
    
    # Notification Settings
    notifications: NotificationSettings
    
    # Privacy Settings
    privacy: PrivacySettings
    
    # Display Settings
    display: DisplaySettings
    
    # Security Settings
    security: SecuritySettings
    
    created_at: datetime
    updated_at: datetime
```

### 3.3. Notification Settings

```python
class NotificationSettings:
    # Push Notifications
    push_enabled: bool = True
    push_order_updates: bool = True
    push_vote_requests: bool = True
    push_group_messages: bool = True
    push_price_alerts: bool = True
    push_parent_requests: bool = True    # For children
    
    # Email Notifications
    email_enabled: bool = True
    email_daily_digest: bool = True
    email_weekly_report: bool = True
    email_security_alerts: bool = True
    
    # SMS Notifications
    sms_enabled: bool = False
    sms_critical_only: bool = True
```

### 3.4. Privacy Settings

```python
class PrivacySettings:
    # Profile Visibility
    profile_public: bool = False
    show_full_name: bool = True
    show_avatar: bool = True
    
    # Discovery
    discoverable_by_email: bool = True
    discoverable_by_phone: bool = False
    discoverable_by_name: bool = False
    
    # Activity
    show_online_status: bool = True
    show_last_active: bool = False
    
    # Portfolio (for group members)
    show_portfolio_to_group: bool = True
    show_trade_history_to_group: bool = False
```

### 3.5. Child Settings (Parent-managed)

```python
class ChildSettings:
    """Settings for child accounts, managed by parent"""
    
    child_id: str
    parent_id: str
    
    # Investment Limits
    daily_limit: float = 1000000        # VND
    monthly_limit: float = 10000000     # VND
    per_trade_limit: float = 500000     # VND
    
    # Time Restrictions
    trading_hours_start: time = time(8, 0)
    trading_hours_end: time = time(17, 0)
    trading_days: List[int] = [0,1,2,3,4]  # Mon-Fri
    
    # Symbol Restrictions
    blacklist_symbols: List[str] = []
    whitelist_only: bool = False
    whitelist_symbols: List[str] = []
    
    # Approval Settings
    require_approval_above: float = 200000  # Auto-approve below this
    auto_approve_whitelist: bool = True
    
    # Access
    login_enabled: bool = True
    login_hours_start: time = time(6, 0)
    login_hours_end: time = time(22, 0)
```

### 3.6. Email Value Object

```python
@dataclass(frozen=True)
class Email(ValueObject):
    value: str
    
    def __post_init__(self):
        if not self._is_valid_email(self.value):
            raise ValueError(f"Invalid email: {self.value}")
    
    def _is_valid_email(self, email: str) -> bool:
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @property
    def domain(self) -> str:
        return self.value.split('@')[1]
    
    @property
    def local_part(self) -> str:
        return self.value.split('@')[0]
```

### 3.7. PhoneNumber Value Object

```python
@dataclass(frozen=True)
class PhoneNumber(ValueObject):
    value: str
    country_code: str = "+84"
    
    def __post_init__(self):
        if not self._is_valid_phone(self.value):
            raise ValueError(f"Invalid phone: {self.value}")
    
    def _is_valid_phone(self, phone: str) -> bool:
        # Vietnamese phone: starts with 0, 9-10 digits
        return bool(re.match(r'^0[35789]\d{8}$', phone))
    
    @property
    def full_number(self) -> str:
        return f"{self.country_code}{self.value.lstrip('0')}"
    
    @property
    def formatted(self) -> str:
        # Format: 0901 234 567
        return f"{self.value[:4]} {self.value[4:7]} {self.value[7:]}"
```

---

## 4. API SPECIFICATIONS

### 4.1. GET /api/v1/users/me

**Lấy profile của current user**

**Request:**
```http
GET /api/v1/users/me
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "id": "uuid-xxx",
    "email": "user@example.com",
    "full_name": "Nguyen Van A",
    "phone": "0901234567",
    "date_of_birth": "1990-01-15",
    "avatar_url": "https://cdn.example.com/avatars/xxx.jpg",
    "bio": "Investment enthusiast",
    "role": "PARENT",
    "status": "ACTIVE",
    "parent_id": null,
    "children_count": 2,
    "broker_accounts_count": 1,
    "groups_count": 3,
    "created_at": "2025-01-01T10:00:00Z",
    "updated_at": "2025-12-22T10:00:00Z",
    "last_login_at": "2025-12-22T08:00:00Z"
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 4.2. PUT /api/v1/users/me

**Cập nhật profile**

**Request:**
```http
PUT /api/v1/users/me
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "full_name": "Nguyen Van A Updated",
  "phone": "0901234568",
  "date_of_birth": "1990-01-15",
  "avatar_url": "https://cdn.example.com/avatars/new.jpg",
  "bio": "Updated bio"
}
```

**Request Schema:**
| Field | Type | Required | Validation |
|-------|------|----------|------------|
| full_name | string | No | 2-100 chars |
| phone | string | No | Vietnamese phone format |
| date_of_birth | date | No | Must be in past |
| avatar_url | string | No | Valid URL |
| bio | string | No | Max 500 chars |

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "id": "uuid-xxx",
    "full_name": "Nguyen Van A Updated",
    "phone": "0901234568",
    ...
  },
  "message": "Profile updated successfully",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 4.3. GET /api/v1/users/{user_id}

**Lấy profile của user khác (public info)**

**Request:**
```http
GET /api/v1/users/uuid-yyy
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "id": "uuid-yyy",
    "full_name": "Tran Van B",
    "avatar_url": "https://cdn.example.com/avatars/yyy.jpg",
    "bio": "Investor",
    "role": "ADULT",
    "status": "ACTIVE",
    "is_connection": false,
    "shared_groups": ["group-uuid-1"]
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

**Note:** Chỉ trả về public fields dựa trên privacy settings

---

### 4.4. POST /api/v1/users/me/children

**Tạo tài khoản con**

**Request:**
```http
POST /api/v1/users/me/children
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "full_name": "Nguyen Van Con",
  "date_of_birth": "2012-05-20",
  "nickname": "Con",
  "avatar_url": "https://cdn.example.com/avatars/child.jpg"
}
```

**Request Schema:**
| Field | Type | Required | Validation |
|-------|------|----------|------------|
| full_name | string | Yes | 2-100 chars |
| date_of_birth | date | Yes | 7-17 years old |
| nickname | string | No | 1-50 chars |
| avatar_url | string | No | Valid URL |

**Response - Success (201):**
```json
{
  "success": true,
  "data": {
    "id": "child-uuid-xxx",
    "full_name": "Nguyen Van Con",
    "nickname": "Con",
    "date_of_birth": "2012-05-20",
    "age": 13,
    "role": "CHILD",
    "status": "ACTIVE",
    "parent_id": "parent-uuid-xxx",
    "auto_generated_email": "child_xxx@smartvest.internal",
    "settings": {
      "daily_limit": 1000000,
      "monthly_limit": 10000000,
      "per_trade_limit": 500000
    },
    "created_at": "2025-12-22T10:00:00Z"
  },
  "message": "Child account created",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

**Error Codes:**
| Code | HTTP Status | Description |
|------|-------------|-------------|
| ERR_NOT_PARENT | 403 | User không phải PARENT |
| ERR_INVALID_AGE | 400 | Child không trong range 7-17 |
| ERR_MAX_CHILDREN | 400 | Đã đạt max 5 children |

---

### 4.5. GET /api/v1/users/me/children

**Lấy danh sách children**

**Request:**
```http
GET /api/v1/users/me/children
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "children": [
      {
        "id": "child-uuid-1",
        "full_name": "Nguyen Van Con 1",
        "nickname": "Con 1",
        "date_of_birth": "2012-05-20",
        "age": 13,
        "avatar_url": "...",
        "status": "ACTIVE",
        "last_login_at": "2025-12-21T15:00:00Z",
        "today_spent": 200000,
        "daily_limit": 1000000,
        "pending_requests": 2
      },
      {
        "id": "child-uuid-2",
        "full_name": "Nguyen Van Con 2",
        "nickname": "Con 2",
        "date_of_birth": "2015-08-10",
        "age": 10,
        "avatar_url": "...",
        "status": "ACTIVE",
        "last_login_at": null,
        "today_spent": 0,
        "daily_limit": 500000,
        "pending_requests": 0
      }
    ],
    "total": 2
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 4.6. GET /api/v1/users/me/children/{child_id}

**Lấy chi tiết một child**

**Request:**
```http
GET /api/v1/users/me/children/child-uuid-1
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "profile": {
      "id": "child-uuid-1",
      "full_name": "Nguyen Van Con 1",
      "nickname": "Con 1",
      "date_of_birth": "2012-05-20",
      "age": 13,
      "avatar_url": "...",
      "status": "ACTIVE",
      "created_at": "2025-01-01T10:00:00Z"
    },
    "settings": {
      "daily_limit": 1000000,
      "monthly_limit": 10000000,
      "per_trade_limit": 500000,
      "trading_hours_start": "08:00",
      "trading_hours_end": "17:00",
      "require_approval_above": 200000,
      "blacklist_symbols": ["PENNY1", "PENNY2"],
      "whitelist_only": false,
      "login_enabled": true
    },
    "statistics": {
      "today_spent": 200000,
      "this_month_spent": 3500000,
      "total_trades": 45,
      "pending_requests": 2,
      "virtual_balance": 5000000,
      "portfolio_value": 12000000
    }
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 4.7. PUT /api/v1/users/me/children/{child_id}

**Cập nhật thông tin child**

**Request:**
```http
PUT /api/v1/users/me/children/child-uuid-1
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "profile": {
    "full_name": "Nguyen Van Con 1 Updated",
    "nickname": "Con Yeu"
  },
  "settings": {
    "daily_limit": 1500000,
    "per_trade_limit": 700000,
    "blacklist_symbols": ["PENNY1", "PENNY2", "PENNY3"],
    "require_approval_above": 300000
  }
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "id": "child-uuid-1",
    "full_name": "Nguyen Van Con 1 Updated",
    ...
  },
  "message": "Child profile updated",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 4.8. DELETE /api/v1/users/me/children/{child_id}

**Xóa tài khoản child**

**Request:**
```http
DELETE /api/v1/users/me/children/child-uuid-1
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "password": "parent_password",
  "reason": "Child turned 18"
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "message": "Child account deactivated",
  "data": {
    "virtual_balance_transferred": 5000000,
    "positions_transferred": true
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

**Note:** Virtual balance và positions được transfer về parent account

---

### 4.9. GET /api/v1/users/me/settings

**Lấy user settings**

**Request:**
```http
GET /api/v1/users/me/settings
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "notifications": {
      "push_enabled": true,
      "push_order_updates": true,
      "push_vote_requests": true,
      "push_group_messages": true,
      "push_price_alerts": true,
      "email_enabled": true,
      "email_daily_digest": true,
      "email_weekly_report": true,
      "sms_enabled": false
    },
    "privacy": {
      "profile_public": false,
      "discoverable_by_email": true,
      "discoverable_by_phone": false,
      "show_portfolio_to_group": true
    },
    "display": {
      "language": "vi",
      "theme": "light",
      "currency_display": "VND",
      "number_format": "vi-VN"
    },
    "security": {
      "two_factor_enabled": false,
      "login_notification": true,
      "session_timeout_minutes": 30
    }
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 4.10. PUT /api/v1/users/me/settings

**Cập nhật settings**

**Request:**
```http
PUT /api/v1/users/me/settings
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "notifications": {
    "push_enabled": true,
    "email_daily_digest": false
  },
  "privacy": {
    "discoverable_by_phone": true
  }
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "notifications": {...},
    "privacy": {...},
    ...
  },
  "message": "Settings updated",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 4.11. DELETE /api/v1/users/me

**Soft delete tài khoản**

**Request:**
```http
DELETE /api/v1/users/me
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "password": "current_password",
  "reason": "No longer using the service",
  "feedback": "Optional feedback text"
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "message": "Account deactivated. You have 30 days to recover.",
  "data": {
    "recovery_deadline": "2026-01-21T10:00:00Z",
    "data_deletion_date": "2026-01-21T10:00:00Z"
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

**Error Codes:**
| Code | HTTP Status | Description |
|------|-------------|-------------|
| ERR_PENDING_ORDERS | 400 | Có pending orders |
| ERR_ACTIVE_POSITIONS | 400 | Có virtual positions chưa settle |
| ERR_GROUP_OWNER | 400 | Đang là owner của active group |
| ERR_HAS_CHILDREN | 400 | Có children chưa được transfer |

---

### 4.12. POST /api/v1/users/me/recover

**Khôi phục tài khoản đã xóa**

**Request:**
```http
POST /api/v1/users/me/recover
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "current_password"
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "message": "Account recovered successfully",
  "data": {
    "user_id": "uuid-xxx",
    "status": "ACTIVE"
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 4.13. GET /api/v1/users/search

**Tìm kiếm users**

**Request:**
```http
GET /api/v1/users/search?q=nguyen&type=name&limit=20
Authorization: Bearer {access_token}
```

**Query Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| q | string | Yes | Search query |
| type | enum | No | email, phone, name, id (default: name) |
| limit | int | No | Max results (default: 20, max: 100) |
| cursor | string | No | Pagination cursor |

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "users": [
      {
        "id": "uuid-xxx",
        "full_name": "Nguyen Van A",
        "avatar_url": "...",
        "mutual_groups": 2
      },
      {
        "id": "uuid-yyy",
        "full_name": "Nguyen Thi B",
        "avatar_url": "...",
        "mutual_groups": 0
      }
    ],
    "total": 15,
    "next_cursor": "cursor-xxx"
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 4.14. POST /api/v1/users/me/avatar

**Upload avatar**

**Request:**
```http
POST /api/v1/users/me/avatar
Authorization: Bearer {access_token}
Content-Type: multipart/form-data

file: <binary image data>
```

**Validation:**
- Max size: 5MB
- Allowed types: image/jpeg, image/png, image/webp
- Will be resized to 256x256

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "avatar_url": "https://cdn.example.com/avatars/uuid-xxx.jpg"
  },
  "message": "Avatar uploaded",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

## 5. WORKFLOWS

### 5.1. Parent-Child Account Creation Flow

```
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│  ADULT  │───►│ POST        │───►│ Validate    │───►│ Create Child  │
│  User   │    │ /me/children│    │ - Age 7-17  │    │ Account       │
└─────────┘    └─────────────┘    │ - Max 5     │    │ role=CHILD    │
                                   └─────────────┘    └───────────────┘
                                                              │
                                                              ▼
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│ PARENT  │◄───│ Promote     │◄───│ Link Parent │◄───│ Generate      │
│  User   │    │ to PARENT   │    │ to Child    │    │ Credentials   │
└─────────┘    └─────────────┘    └─────────────┘    └───────────────┘
```

### 5.2. Account Deletion Flow

```
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│  User   │───►│ DELETE /me  │───►│ Verify      │───►│ Check         │
│         │    │ + password  │    │ Password    │    │ Blockers      │
└─────────┘    └─────────────┘    └─────────────┘    └───────────────┘
                                                              │
                                         Has Blockers?        │
                                   ┌──────────┬──────────────┘
                                   │ Yes      │ No
                                   ▼          ▼
                            ┌───────────┐  ┌───────────────┐
                            │ Return    │  │ Soft Delete   │
                            │ Error     │  │ status=INACTIVE│
                            └───────────┘  └───────────────┘
                                                   │
                                                   ▼
                                           ┌───────────────┐
                                           │ Schedule Data │
                                           │ Deletion (30d)│
                                           └───────────────┘
```

### 5.3. Child Management Flow

```
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│ Parent  │───►│ View Child  │───►│ GET /me/    │───►│ Child Profile │
│         │    │ Dashboard   │    │ children/id │    │ + Stats       │
└─────────┘    └─────────────┘    └─────────────┘    └───────────────┘
     │
     │         ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
     └────────►│ Update      │───►│ PUT /me/    │───►│ Apply New     │
               │ Settings    │    │ children/id │    │ Limits/Rules  │
               └─────────────┘    └─────────────┘    └───────────────┘
```

---

## 6. BUSINESS RULES

### 6.1. User Creation Rules

| Rule ID | Description |
|---------|-------------|
| BR-USER-001 | Email phải unique trong system |
| BR-USER-002 | Phone phải đúng format VN |
| BR-USER-003 | Full name: 2-100 characters |
| BR-USER-004 | Bio: max 500 characters |
| BR-USER-005 | New accounts default status = PENDING_VERIFICATION |

### 6.2. Parent-Child Rules

| Rule ID | Description |
|---------|-------------|
| BR-USER-010 | Child phải 7-17 tuổi |
| BR-USER-011 | Max 5 children per parent |
| BR-USER-012 | Tạo child tự động promote ADULT → PARENT |
| BR-USER-013 | Child không thể tự register, phải qua parent |
| BR-USER-014 | Child không discoverable trong search |
| BR-USER-015 | Khi child turns 18, auto-convert to ADULT (cần verify) |

### 6.3. Account Status Rules

| Rule ID | Description |
|---------|-------------|
| BR-USER-020 | Only ACTIVE accounts có thể trade |
| BR-USER-021 | SUSPENDED không thể login |
| BR-USER-022 | INACTIVE có 30 ngày để recover |
| BR-USER-023 | Sau 30 ngày INACTIVE → data được xóa vĩnh viễn |
| BR-USER-024 | Admin có thể force any status change |

### 6.4. Deletion Rules

| Rule ID | Description |
|---------|-------------|
| BR-USER-030 | Không thể delete nếu có pending orders |
| BR-USER-031 | Không thể delete nếu là group owner |
| BR-USER-032 | Parent không thể delete nếu còn children |
| BR-USER-033 | Virtual positions phải được settle trước delete |

---

## 7. ERROR HANDLING

### 7.1. Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| ERR_USER_NOT_FOUND | 404 | User không tồn tại |
| ERR_EMAIL_EXISTS | 400 | Email đã được sử dụng |
| ERR_PHONE_EXISTS | 400 | Phone đã được sử dụng |
| ERR_INVALID_PHONE | 400 | Phone format không hợp lệ |
| ERR_INVALID_EMAIL | 400 | Email format không hợp lệ |
| ERR_NOT_PARENT | 403 | User không phải PARENT |
| ERR_INVALID_AGE | 400 | Child không trong range 7-17 |
| ERR_MAX_CHILDREN | 400 | Đã đạt max children |
| ERR_CHILD_NOT_FOUND | 404 | Child không tồn tại hoặc không thuộc parent |
| ERR_PENDING_ORDERS | 400 | Không thể delete vì có pending orders |
| ERR_ACTIVE_POSITIONS | 400 | Không thể delete vì có positions |
| ERR_GROUP_OWNER | 400 | Không thể delete vì là group owner |
| ERR_HAS_CHILDREN | 400 | Không thể delete vì còn children |
| ERR_ACCOUNT_SUSPENDED | 403 | Account bị suspended |
| ERR_RECOVERY_EXPIRED | 400 | Recovery period đã hết |

---

## 8. TEST CASES

### 8.1. Profile Tests

| TC-ID | Description | Input | Expected |
|-------|-------------|-------|----------|
| TC-USER-P001 | Get own profile | Valid token | 200, full profile |
| TC-USER-P002 | Get other user profile | Valid token, public user | 200, limited fields |
| TC-USER-P003 | Get private user profile | Valid token, private user | 200, minimal fields |
| TC-USER-P004 | Update valid profile | Valid data | 200, updated |
| TC-USER-P005 | Update with invalid phone | Bad phone | 400, error |

### 8.2. Child Management Tests

| TC-ID | Description | Input | Expected |
|-------|-------------|-------|----------|
| TC-USER-C001 | Create child as ADULT | Valid child data | 201, child created |
| TC-USER-C002 | Create child with invalid age | Age 5 | 400, ERR_INVALID_AGE |
| TC-USER-C003 | Create 6th child | Parent has 5 | 400, ERR_MAX_CHILDREN |
| TC-USER-C004 | Get children list | Parent token | 200, children list |
| TC-USER-C005 | Update child settings | Valid settings | 200, updated |
| TC-USER-C006 | Non-parent create child | ADULT token | 201 (auto promote) |

### 8.3. Deletion Tests

| TC-ID | Description | Input | Expected |
|-------|-------------|-------|----------|
| TC-USER-D001 | Delete clean account | No blockers | 200, INACTIVE |
| TC-USER-D002 | Delete with pending orders | Has orders | 400, ERR_PENDING_ORDERS |
| TC-USER-D003 | Delete group owner | Owns group | 400, ERR_GROUP_OWNER |
| TC-USER-D004 | Recover within 30 days | Valid credentials | 200, ACTIVE |
| TC-USER-D005 | Recover after 30 days | Expired | 400, ERR_RECOVERY_EXPIRED |

---

## 9. DEPENDENCIES

### 9.1. Internal Dependencies
- Auth Module (authentication, password verification)
- Group Module (check group ownership)
- Order Module (check pending orders)
- Ledger Module (check virtual positions)
- Notification Module (email, push)

### 9.2. External Dependencies
| Dependency | Purpose |
|------------|---------|
| PostgreSQL | User data storage |
| Redis | Cache user sessions, settings |
| S3/CDN | Avatar storage |
| Email Service | Notifications |

### 9.3. Configuration
```yaml
user:
  profile:
    max_name_length: 100
    max_bio_length: 500
    avatar_max_size_mb: 5
    avatar_formats: ["jpeg", "png", "webp"]
    avatar_size: 256
  
  children:
    min_age: 7
    max_age: 17
    max_per_parent: 5
    default_daily_limit: 1000000
    default_per_trade_limit: 500000
  
  deletion:
    recovery_period_days: 30
    require_password: true
```

---

*Document Version: 1.0 | Last Updated: 2025-12-22 | Status: Draft*
