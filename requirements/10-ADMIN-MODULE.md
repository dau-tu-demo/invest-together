# MODULE 10: ADMIN & OPERATIONS

| **Module** | Admin & Operations |
| :--- | :--- |
| **Version** | 1.0 |
| **Status** | Draft |
| **Priority** | P1 - High |
| **Owner** | Platform Team |

---

## 📋 MỤC LỤC

1. [Tổng quan Module](#1-tổng-quan-module)
2. [Admin Roles & Permissions](#2-admin-roles--permissions)
3. [Use Cases](#3-use-cases)
4. [Data Models](#4-data-models)
5. [API Specifications](#5-api-specifications)
6. [Dashboard & Monitoring](#6-dashboard--monitoring)
7. [Audit Logging](#7-audit-logging)
8. [User Management](#8-user-management)
9. [System Configuration](#9-system-configuration)
10. [Workflows](#10-workflows)
11. [Business Rules](#11-business-rules)
12. [Error Handling](#12-error-handling)
13. [Test Cases](#13-test-cases)

---

## 1. TỔNG QUAN MODULE

### 1.1. Mục đích
Module Admin & Operations cung cấp công cụ quản trị và vận hành hệ thống:
- User management (KYC, suspend, ban)
- System monitoring và health checks
- Audit logging cho compliance
- Configuration management
- Support tools

### 1.2. Admin Portal Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                    ADMIN PORTAL ARCHITECTURE                         │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│   ┌─────────────────────────────────────────────────────────────┐   │
│   │                     ADMIN WEB APP                            │   │
│   │   (React/Next.js - Separate from main app)                  │   │
│   └─────────────────────────────────────────────────────────────┘   │
│                              │                                       │
│                              │ API Calls                            │
│                              ▼                                       │
│   ┌─────────────────────────────────────────────────────────────┐   │
│   │                    ADMIN API LAYER                           │   │
│   │   /msadmin/* endpoints                                       │   │
│   │   Role-based access control                                  │   │
│   │   Rate limiting                                              │   │
│   └─────────────────────────────────────────────────────────────┘   │
│                              │                                       │
│          ┌───────────────────┼───────────────────┐                  │
│          │                   │                   │                  │
│          ▼                   ▼                   ▼                  │
│   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐          │
│   │    User     │     │   System    │     │    Audit    │          │
│   │ Management  │     │ Monitoring  │     │   Logging   │          │
│   └─────────────┘     └─────────────┘     └─────────────┘          │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 2. ADMIN ROLES & PERMISSIONS

### 2.1. Role Hierarchy

| Role | Description | Level |
|------|-------------|-------|
| **SUPER_ADMIN** | Full system access | 100 |
| **ADMIN** | User & content management | 80 |
| **MODERATOR** | Content review, limited user actions | 60 |
| **SUPPORT** | View-only + user support tools | 40 |
| **ANALYST** | View analytics & reports only | 20 |

### 2.2. Permission Matrix

| Permission | SUPER_ADMIN | ADMIN | MODERATOR | SUPPORT | ANALYST |
|------------|:-----------:|:-----:|:---------:|:-------:|:-------:|
| View users | ✅ | ✅ | ✅ | ✅ | ❌ |
| Edit users | ✅ | ✅ | ❌ | ❌ | ❌ |
| Suspend users | ✅ | ✅ | ✅ | ❌ | ❌ |
| Ban users | ✅ | ✅ | ❌ | ❌ | ❌ |
| Delete users | ✅ | ❌ | ❌ | ❌ | ❌ |
| View audit logs | ✅ | ✅ | ✅ | ✅ | ❌ |
| Export data | ✅ | ✅ | ❌ | ❌ | ✅ |
| System config | ✅ | ❌ | ❌ | ❌ | ❌ |
| View metrics | ✅ | ✅ | ✅ | ✅ | ✅ |
| Manage admins | ✅ | ❌ | ❌ | ❌ | ❌ |
| Impersonate user | ✅ | ✅ | ❌ | ❌ | ❌ |

---

## 3. USE CASES

### UC-ADM-001: Admin Login

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-ADM-001 |
| **Name** | Admin Login |
| **Actor** | Admin |
| **Priority** | P0 |
| **Postcondition** | Admin logged in |

**Main Flow:**
1. Admin navigate to admin portal
2. Admin enter credentials
3. System verify MFA (required)
4. System check admin role
5. System create admin session
6. System log login event
7. Admin sees dashboard

---

### UC-ADM-002: View User Details

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-ADM-002 |
| **Name** | View User Details |
| **Actor** | Admin/Support |
| **Priority** | P0 |
| **Postcondition** | User details displayed |

**Main Flow:**
1. Admin search for user
2. Admin select user from results
3. System display user profile:
   - Basic info
   - Account status
   - Linked brokers
   - Groups membership
   - Activity history
   - Audit logs
4. Admin can view sensitive data (masked by default)

---

### UC-ADM-003: Suspend User

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-ADM-003 |
| **Name** | Suspend User Account |
| **Actor** | Admin/Moderator |
| **Priority** | P0 |
| **Postcondition** | User suspended |

**Main Flow:**
1. Admin select user
2. Admin click "Suspend"
3. Admin select reason + duration
4. Admin enter notes
5. System confirm action
6. System suspend account
7. System invalidate sessions
8. System send notification to user
9. System log audit event

---

### UC-ADM-004: Review KYC

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-ADM-004 |
| **Name** | Review KYC Submission |
| **Actor** | Admin |
| **Priority** | P0 |
| **Postcondition** | KYC approved/rejected |

**Main Flow:**
1. Admin open KYC queue
2. Admin select pending submission
3. System display documents:
   - ID card images
   - Selfie verification
   - Extracted data
4. Admin verify information
5. Admin approve or reject
6. If rejected, enter reason
7. System update user status
8. System notify user
9. System log audit event

---

### UC-ADM-005: View System Health

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-ADM-005 |
| **Name** | System Health Dashboard |
| **Actor** | Admin |
| **Priority** | P0 |
| **Postcondition** | Health status displayed |

---

### UC-ADM-006: View Audit Logs

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-ADM-006 |
| **Name** | View Audit Logs |
| **Actor** | Admin |
| **Priority** | P0 |
| **Postcondition** | Logs displayed |

---

### UC-ADM-007: Impersonate User

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-ADM-007 |
| **Name** | Impersonate User for Support |
| **Actor** | SUPER_ADMIN/ADMIN |
| **Priority** | P1 |
| **Postcondition** | Admin sees user's view |

**Main Flow:**
1. Admin select user
2. Admin click "Impersonate"
3. Admin confirm with MFA
4. System create impersonation session
5. System log impersonation start
6. Admin sees app as user (read-only)
7. Admin ends impersonation
8. System log impersonation end

---

### UC-ADM-008: System Configuration

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-ADM-008 |
| **Name** | Manage System Config |
| **Actor** | SUPER_ADMIN |
| **Priority** | P1 |
| **Postcondition** | Config updated |

---

### UC-ADM-009: Generate Report

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-ADM-009 |
| **Name** | Generate Analytics Report |
| **Actor** | Admin/Analyst |
| **Priority** | P1 |
| **Postcondition** | Report generated |

---

## 4. DATA MODELS

### 4.1. AdminUser

```python
@dataclass
class AdminUser:
    """Admin user account"""
    
    id: str
    email: str
    name: str
    
    # Role
    role: AdminRole
    permissions: List[Permission]
    
    # Security
    password_hash: str
    mfa_enabled: bool = True
    mfa_secret: Optional[str]
    
    # Status
    status: AdminStatus             # ACTIVE, SUSPENDED, DISABLED
    
    # Metadata
    last_login: Optional[datetime]
    login_count: int = 0
    failed_login_count: int = 0
    
    created_at: datetime
    created_by: str
    updated_at: datetime
```

### 4.2. AuditLog

```python
@dataclass
class AuditLog:
    """Audit log entry"""
    
    id: str
    timestamp: datetime
    
    # Actor
    actor_type: ActorType           # ADMIN, SYSTEM, USER
    actor_id: str
    actor_name: str
    actor_ip: Optional[str]
    
    # Action
    action: AuditAction             # USER_SUSPENDED, KYC_APPROVED, etc
    action_category: ActionCategory # USER, SYSTEM, SECURITY
    
    # Target
    target_type: Optional[str]      # USER, GROUP, ORDER, etc
    target_id: Optional[str]
    
    # Details
    details: Dict[str, Any]
    previous_state: Optional[Dict]
    new_state: Optional[Dict]
    
    # Notes
    notes: Optional[str]
    
    # Status
    severity: LogSeverity           # INFO, WARNING, CRITICAL
```

### 4.3. SystemConfig

```python
@dataclass
class SystemConfig:
    """System configuration"""
    
    key: str
    value: Any
    value_type: ConfigValueType     # STRING, INT, BOOL, JSON
    
    category: str                   # SECURITY, LIMITS, FEATURES, etc
    description: str
    
    # Constraints
    min_value: Optional[Any]
    max_value: Optional[Any]
    allowed_values: Optional[List]
    
    # Metadata
    is_sensitive: bool = False
    requires_restart: bool = False
    
    updated_at: datetime
    updated_by: str
```

### 4.4. KYCSubmission

```python
@dataclass
class KYCSubmission:
    """KYC submission for review"""
    
    id: str
    user_id: str
    
    # Documents
    id_card_front: str              # S3 URL
    id_card_back: str
    selfie: str
    
    # Extracted data
    extracted_name: str
    extracted_id_number: str
    extracted_dob: date
    extracted_address: str
    
    # Verification
    face_match_score: float         # AI verification
    id_valid: bool
    
    # Status
    status: KYCStatus               # PENDING, APPROVED, REJECTED
    rejection_reason: Optional[str]
    
    # Review
    reviewed_by: Optional[str]
    reviewed_at: Optional[datetime]
    
    submitted_at: datetime
```

### 4.5. SupportTicket

```python
@dataclass
class SupportTicket:
    """User support ticket"""
    
    id: str
    user_id: str
    
    # Ticket info
    subject: str
    description: str
    category: TicketCategory
    priority: TicketPriority
    
    # Status
    status: TicketStatus            # OPEN, IN_PROGRESS, RESOLVED, CLOSED
    
    # Assignment
    assigned_to: Optional[str]
    
    # Communication
    messages: List[TicketMessage]
    
    # Resolution
    resolution: Optional[str]
    resolved_at: Optional[datetime]
    
    created_at: datetime
    updated_at: datetime
```

### 4.6. Enums

```python
class AdminRole(str, Enum):
    SUPER_ADMIN = "SUPER_ADMIN"
    ADMIN = "ADMIN"
    MODERATOR = "MODERATOR"
    SUPPORT = "SUPPORT"
    ANALYST = "ANALYST"

class AuditAction(str, Enum):
    # User actions
    USER_CREATED = "USER_CREATED"
    USER_UPDATED = "USER_UPDATED"
    USER_SUSPENDED = "USER_SUSPENDED"
    USER_UNSUSPENDED = "USER_UNSUSPENDED"
    USER_BANNED = "USER_BANNED"
    USER_DELETED = "USER_DELETED"
    
    # KYC
    KYC_SUBMITTED = "KYC_SUBMITTED"
    KYC_APPROVED = "KYC_APPROVED"
    KYC_REJECTED = "KYC_REJECTED"
    
    # Security
    LOGIN_SUCCESS = "LOGIN_SUCCESS"
    LOGIN_FAILED = "LOGIN_FAILED"
    PASSWORD_CHANGED = "PASSWORD_CHANGED"
    MFA_ENABLED = "MFA_ENABLED"
    MFA_DISABLED = "MFA_DISABLED"
    
    # Admin
    ADMIN_CREATED = "ADMIN_CREATED"
    ADMIN_ROLE_CHANGED = "ADMIN_ROLE_CHANGED"
    IMPERSONATION_START = "IMPERSONATION_START"
    IMPERSONATION_END = "IMPERSONATION_END"
    CONFIG_CHANGED = "CONFIG_CHANGED"
    
    # System
    SYSTEM_MAINTENANCE = "SYSTEM_MAINTENANCE"
    BROKER_DISCONNECTED = "BROKER_DISCONNECTED"

class LogSeverity(str, Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"

class KYCStatus(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"

class TicketStatus(str, Enum):
    OPEN = "OPEN"
    IN_PROGRESS = "IN_PROGRESS"
    WAITING_USER = "WAITING_USER"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"
```

---

## 5. API SPECIFICATIONS

### 5.1. GET /msadmin/health

**System health check**

**Request:**
```http
GET /msadmin/health
Authorization: Bearer {admin_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "status": "HEALTHY",
    "timestamp": "2025-12-22T10:00:00Z",
    "version": "1.0.0",
    "components": {
      "api": {"status": "UP", "latency_ms": 5},
      "database": {"status": "UP", "latency_ms": 12},
      "redis": {"status": "UP", "latency_ms": 2},
      "broker_tcbs": {"status": "UP", "latency_ms": 150},
      "broker_ssi": {"status": "UP", "latency_ms": 180},
      "ai_service": {"status": "UP", "latency_ms": 50}
    },
    "metrics": {
      "active_users": 1250,
      "requests_per_minute": 450,
      "error_rate_percent": 0.5,
      "avg_response_time_ms": 85
    }
  }
}
```

---

### 5.2. GET /msadmin/info

**System information**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "app_name": "SmartVest",
    "version": "1.0.0",
    "environment": "production",
    "build_date": "2025-12-20T10:00:00Z",
    "uptime_hours": 168,
    "database_version": "PostgreSQL 15.2",
    "python_version": "3.11.0"
  }
}
```

---

### 5.3. GET /msadmin/users

**List users**

**Request:**
```http
GET /msadmin/users?status=ACTIVE&search=nguyen&limit=50
Authorization: Bearer {admin_token}
```

**Query Parameters:**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| search | string | null | Search by name, email, phone |
| status | enum | all | ACTIVE, SUSPENDED, BANNED |
| role | enum | all | ADULT, PARENT, CHILD |
| kyc_status | enum | all | PENDING, APPROVED, etc |
| from_date | date | null | Registration from |
| to_date | date | null | Registration to |
| sort | string | created_at | Sort field |
| order | string | desc | asc/desc |
| limit | int | 50 | Max results |
| cursor | string | null | Pagination |

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "users": [
      {
        "id": "user-uuid-1",
        "email": "nguyen.vana@example.com",
        "phone": "+84901234567",
        "name": "Nguyen Van A",
        "role": "PARENT",
        "status": "ACTIVE",
        "kyc_status": "APPROVED",
        "broker_count": 2,
        "group_count": 3,
        "child_count": 2,
        "last_active": "2025-12-22T09:30:00Z",
        "created_at": "2025-01-15T10:00:00Z"
      }
    ],
    "total": 1250,
    "next_cursor": "cursor-xxx"
  }
}
```

---

### 5.4. GET /msadmin/users/{user_id}

**User details**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "id": "user-uuid",
    "email": "nguyen.vana@example.com",
    "phone": "+84901234567",
    "name": "Nguyen Van A",
    "role": "PARENT",
    "status": "ACTIVE",
    "kyc": {
      "status": "APPROVED",
      "approved_at": "2025-01-20T10:00:00Z",
      "id_number": "***456789"
    },
    "security": {
      "mfa_enabled": true,
      "last_password_change": "2025-06-01T10:00:00Z",
      "login_count": 150,
      "failed_login_count": 2
    },
    "brokers": [
      {"type": "TCBS", "connected_at": "2025-02-01T10:00:00Z", "status": "ACTIVE"},
      {"type": "SSI", "connected_at": "2025-03-15T10:00:00Z", "status": "ACTIVE"}
    ],
    "groups": [
      {"id": "group-1", "name": "Family Invest", "role": "ADMIN"},
      {"id": "group-2", "name": "Friends Squad", "role": "MEMBER"}
    ],
    "children": [
      {"id": "child-1", "name": "Nguyen Van Con", "age": 10},
      {"id": "child-2", "name": "Nguyen Thi Gai", "age": 14}
    ],
    "portfolio_summary": {
      "total_value": 150000000,
      "positions_count": 8,
      "groups_value": 50000000
    },
    "activity": {
      "last_login": "2025-12-22T09:30:00Z",
      "orders_count": 45,
      "groups_created": 2
    },
    "created_at": "2025-01-15T10:00:00Z"
  }
}
```

---

### 5.5. POST /msadmin/users/{user_id}/suspend

**Suspend user**

**Request:**
```http
POST /msadmin/users/user-uuid/suspend
Authorization: Bearer {admin_token}
Content-Type: application/json

{
  "reason": "SUSPICIOUS_ACTIVITY",
  "duration_days": 7,
  "notes": "Multiple failed order attempts"
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "user_id": "user-uuid",
    "status": "SUSPENDED",
    "reason": "SUSPICIOUS_ACTIVITY",
    "suspended_until": "2025-12-29T10:00:00Z",
    "suspended_by": "admin-uuid"
  },
  "message": "User suspended successfully"
}
```

---

### 5.6. POST /msadmin/users/{user_id}/unsuspend

**Unsuspend user**

**Request:**
```http
POST /msadmin/users/user-uuid/unsuspend
Authorization: Bearer {admin_token}
Content-Type: application/json

{
  "notes": "Issue resolved after verification"
}
```

---

### 5.7. POST /msadmin/users/{user_id}/ban

**Ban user (permanent)**

**Request:**
```http
POST /msadmin/users/user-uuid/ban
Authorization: Bearer {admin_token}
Content-Type: application/json

{
  "reason": "FRAUD",
  "notes": "Confirmed fraudulent activity"
}
```

---

### 5.8. GET /msadmin/kyc/queue

**KYC review queue**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "submissions": [
      {
        "id": "kyc-uuid-1",
        "user_id": "user-uuid",
        "user_name": "Tran Van B",
        "user_email": "tranvanb@example.com",
        "extracted_name": "TRAN VAN B",
        "extracted_id_number": "012345678901",
        "face_match_score": 0.95,
        "submitted_at": "2025-12-22T08:00:00Z",
        "status": "PENDING"
      }
    ],
    "pending_count": 15,
    "today_reviewed": 23
  }
}
```

---

### 5.9. GET /msadmin/kyc/{kyc_id}

**KYC submission details**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "id": "kyc-uuid",
    "user_id": "user-uuid",
    "user_name": "Tran Van B",
    "documents": {
      "id_card_front_url": "https://s3.../id_front.jpg",
      "id_card_back_url": "https://s3.../id_back.jpg",
      "selfie_url": "https://s3.../selfie.jpg"
    },
    "extracted_data": {
      "name": "TRAN VAN B",
      "id_number": "012345678901",
      "dob": "1990-05-15",
      "address": "123 Nguyen Hue, Q1, HCMC"
    },
    "verification": {
      "id_valid": true,
      "face_match_score": 0.95,
      "name_match": true,
      "dob_match": true
    },
    "status": "PENDING",
    "submitted_at": "2025-12-22T08:00:00Z"
  }
}
```

---

### 5.10. POST /msadmin/kyc/{kyc_id}/approve

**Approve KYC**

**Request:**
```http
POST /msadmin/kyc/kyc-uuid/approve
Authorization: Bearer {admin_token}
Content-Type: application/json

{
  "notes": "All documents verified"
}
```

---

### 5.11. POST /msadmin/kyc/{kyc_id}/reject

**Reject KYC**

**Request:**
```http
POST /msadmin/kyc/kyc-uuid/reject
Authorization: Bearer {admin_token}
Content-Type: application/json

{
  "reason": "DOCUMENT_UNCLEAR",
  "notes": "ID card back image is blurry"
}
```

---

### 5.12. GET /msadmin/audit-logs

**Query audit logs**

**Request:**
```http
GET /msadmin/audit-logs?action=USER_SUSPENDED&actor_id=admin-uuid&limit=100
Authorization: Bearer {admin_token}
```

**Query Parameters:**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| action | enum | all | Filter by action |
| actor_type | enum | all | ADMIN, SYSTEM, USER |
| actor_id | string | all | Specific actor |
| target_type | string | all | USER, GROUP, etc |
| target_id | string | all | Specific target |
| severity | enum | all | INFO, WARNING, CRITICAL |
| from_date | datetime | 7 days ago | Start |
| to_date | datetime | now | End |
| limit | int | 100 | Max results |

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "logs": [
      {
        "id": "log-uuid-1",
        "timestamp": "2025-12-22T10:00:00Z",
        "actor": {
          "type": "ADMIN",
          "id": "admin-uuid",
          "name": "Admin User",
          "ip": "1.2.3.4"
        },
        "action": "USER_SUSPENDED",
        "target": {
          "type": "USER",
          "id": "user-uuid",
          "name": "Nguyen Van A"
        },
        "details": {
          "reason": "SUSPICIOUS_ACTIVITY",
          "duration_days": 7
        },
        "severity": "WARNING"
      }
    ],
    "total": 156
  }
}
```

---

### 5.13. GET /msadmin/metrics

**System metrics**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "users": {
      "total": 15000,
      "active_today": 2500,
      "new_today": 50,
      "new_this_week": 350,
      "by_role": {
        "ADULT": 10000,
        "PARENT": 3500,
        "CHILD": 1500
      }
    },
    "orders": {
      "total_today": 1500,
      "total_value_today": 5000000000,
      "by_status": {
        "FILLED": 1200,
        "PENDING": 150,
        "CANCELLED": 100,
        "REJECTED": 50
      }
    },
    "groups": {
      "total": 2500,
      "active": 2000,
      "by_type": {
        "FRIENDS": 1500,
        "COUPLE": 500,
        "FAMILY": 400,
        "COMMUNITY": 100
      }
    },
    "brokers": {
      "connections": 12000,
      "by_type": {
        "TCBS": 5000,
        "SSI": 4000,
        "VNDIRECT": 3000
      }
    },
    "system": {
      "requests_today": 150000,
      "avg_response_time_ms": 85,
      "error_rate_percent": 0.3
    }
  }
}
```

---

### 5.14. GET /msadmin/config

**List configurations**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "configs": [
      {
        "key": "MAX_GROUPS_PER_USER",
        "value": 10,
        "type": "INT",
        "category": "LIMITS",
        "description": "Maximum groups a user can create"
      },
      {
        "key": "DEFAULT_CHILD_DAILY_LIMIT",
        "value": 1000000,
        "type": "INT",
        "category": "FAMILY",
        "description": "Default daily limit for child accounts"
      },
      {
        "key": "FEATURE_AI_ADVISOR",
        "value": true,
        "type": "BOOL",
        "category": "FEATURES",
        "description": "Enable AI Advisor feature"
      }
    ]
  }
}
```

---

### 5.15. PUT /msadmin/config/{key}

**Update configuration**

**Request:**
```http
PUT /msadmin/config/MAX_GROUPS_PER_USER
Authorization: Bearer {admin_token}
Content-Type: application/json

{
  "value": 15,
  "notes": "Increased limit for premium users"
}
```

---

### 5.16. POST /msadmin/impersonate/{user_id}

**Start impersonation**

**Request:**
```http
POST /msadmin/impersonate/user-uuid
Authorization: Bearer {admin_token}
X-MFA-Token: 123456
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "impersonation_token": "imp-token-xxx",
    "user_id": "user-uuid",
    "user_name": "Nguyen Van A",
    "expires_in": 3600,
    "read_only": true
  },
  "message": "Impersonation started. All actions are logged."
}
```

---

## 6. DASHBOARD & MONITORING

### 6.1. Dashboard Sections

| Section | Description | Refresh |
|---------|-------------|---------|
| **Overview** | Key metrics, health status | 30s |
| **Users** | Active, new, growth chart | 1m |
| **Orders** | Volume, value, status breakdown | 30s |
| **Groups** | Active, proposals, executions | 1m |
| **System** | Response time, error rate, uptime | 10s |
| **Alerts** | Recent warnings, critical issues | Real-time |

### 6.2. Alert Thresholds

| Metric | Warning | Critical |
|--------|---------|----------|
| Error rate | > 1% | > 5% |
| Response time | > 200ms | > 500ms |
| Memory usage | > 70% | > 90% |
| CPU usage | > 70% | > 90% |
| DB connections | > 70% | > 90% |

---

## 7. AUDIT LOGGING

### 7.1. What to Log

| Category | Events |
|----------|--------|
| **Authentication** | Login success/fail, logout, MFA changes |
| **User Management** | Create, update, suspend, ban, delete |
| **Security** | Password change, permission change |
| **Data Access** | Sensitive data view, export |
| **Configuration** | System config changes |
| **Impersonation** | Start, end, actions during |

### 7.2. Log Retention

| Log Type | Retention |
|----------|-----------|
| Security logs | 7 years |
| User action logs | 3 years |
| System logs | 1 year |
| Debug logs | 30 days |

---

## 8. USER MANAGEMENT

### 8.1. Suspension Reasons

| Code | Description |
|------|-------------|
| SUSPICIOUS_ACTIVITY | Unusual patterns detected |
| TOS_VIOLATION | Terms of service violation |
| FRAUD_SUSPECTED | Suspected fraudulent activity |
| USER_REQUEST | User requested suspension |
| SECURITY_BREACH | Account security compromised |
| PENDING_VERIFICATION | Additional verification needed |

### 8.2. Ban Reasons

| Code | Description |
|------|-------------|
| FRAUD | Confirmed fraud |
| ILLEGAL_ACTIVITY | Illegal activity detected |
| REPEATED_VIOLATIONS | Multiple TOS violations |
| IDENTITY_THEFT | Using another's identity |

---

## 9. SYSTEM CONFIGURATION

### 9.1. Configuration Categories

| Category | Examples |
|----------|----------|
| **LIMITS** | Max groups, max children, rate limits |
| **FEATURES** | Feature flags (AI, copy trade, etc) |
| **FAMILY** | Child limits, age ranges |
| **SECURITY** | Session timeout, password policy |
| **NOTIFICATIONS** | Rate limits, quiet hours default |

### 9.2. Feature Flags

```json
{
  "FEATURE_AI_ADVISOR": true,
  "FEATURE_COPY_TRADE": false,
  "FEATURE_KIDS_MODE": true,
  "FEATURE_CRYPTO": false,
  "FEATURE_DEMO_MODE": true
}
```

---

## 10. WORKFLOWS

### 10.1. KYC Review Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                       KYC REVIEW FLOW                                │
└─────────────────────────────────────────────────────────────────────┘

USER                    SYSTEM                      ADMIN
  │                        │                          │
  │ Submit documents       │                          │
  │───────────────────────►│                          │
  │                        │                          │
  │                        │ AI verification          │
  │                        │ • Face match             │
  │                        │ • ID validation          │
  │                        │ • Data extraction        │
  │                        │                          │
  │                        │ Add to queue             │
  │                        │─────────────────────────►│
  │                        │                          │
  │                        │                          │ Review submission
  │                        │                          │ Check documents
  │                        │                          │
  │                        │                          │ Approve / Reject
  │                        │◄─────────────────────────│
  │                        │                          │
  │                        │ Update user status       │
  │                        │ Log audit event          │
  │                        │                          │
  │ Notification           │                          │
  │◄───────────────────────│                          │
```

### 10.2. User Suspension Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                     USER SUSPENSION FLOW                             │
└─────────────────────────────────────────────────────────────────────┘

ADMIN                   SYSTEM                      USER
  │                        │                          │
  │ Initiate suspension    │                          │
  │───────────────────────►│                          │
  │                        │                          │
  │                        │ 1. Update user status    │
  │                        │ 2. Invalidate sessions   │
  │                        │ 3. Disable API access    │
  │                        │ 4. Cancel pending orders │
  │                        │ 5. Log audit event       │
  │                        │                          │
  │                        │ Send notification        │
  │                        │─────────────────────────►│
  │                        │                          │
  │                        │ Schedule unsuspension    │
  │                        │ (if duration set)        │
  │                        │                          │
  │ Confirmation           │                          │
  │◄───────────────────────│                          │
```

---

## 11. BUSINESS RULES

### 11.1. Admin Rules

| Rule ID | Description |
|---------|-------------|
| BR-ADM-001 | Admin login requires MFA |
| BR-ADM-002 | Impersonation requires SUPER_ADMIN/ADMIN role |
| BR-ADM-003 | All admin actions are logged |
| BR-ADM-004 | Config changes require SUPER_ADMIN |
| BR-ADM-005 | Cannot self-delete or self-ban |

### 11.2. User Management Rules

| Rule ID | Description |
|---------|-------------|
| BR-ADM-010 | Suspension max duration: 90 days |
| BR-ADM-011 | Ban requires reason and notes |
| BR-ADM-012 | Cannot ban user with active orders |
| BR-ADM-013 | Child account follows parent status |

### 11.3. Audit Rules

| Rule ID | Description |
|---------|-------------|
| BR-ADM-020 | Audit logs are immutable |
| BR-ADM-021 | Sensitive data access logged |
| BR-ADM-022 | Failed actions also logged |

---

## 12. ERROR HANDLING

### 12.1. Error Codes

| Code | HTTP | Description |
|------|------|-------------|
| ERR_ADMIN_UNAUTHORIZED | 401 | Not authenticated |
| ERR_ADMIN_FORBIDDEN | 403 | No permission |
| ERR_USER_NOT_FOUND | 404 | User not found |
| ERR_ALREADY_SUSPENDED | 400 | User already suspended |
| ERR_CANNOT_SELF_ACTION | 400 | Cannot perform on self |
| ERR_INVALID_DURATION | 400 | Invalid suspension duration |
| ERR_KYC_NOT_FOUND | 404 | KYC submission not found |
| ERR_CONFIG_INVALID | 400 | Invalid config value |

---

## 13. TEST CASES

### 13.1. Auth Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-ADM-001 | Admin login with MFA | 200, token |
| TC-ADM-002 | Admin login without MFA | 401 |
| TC-ADM-003 | Wrong credentials | 401 |
| TC-ADM-004 | Disabled admin | 403 |

### 13.2. User Management Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-ADM-U001 | Search users | Results returned |
| TC-ADM-U002 | Suspend user | Status changed |
| TC-ADM-U003 | Suspend already suspended | Error |
| TC-ADM-U004 | Ban user | Status changed |
| TC-ADM-U005 | Self-suspend | Error |

### 13.3. KYC Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-ADM-K001 | Approve KYC | Status APPROVED |
| TC-ADM-K002 | Reject KYC | Status REJECTED |
| TC-ADM-K003 | Approve already approved | Error |

### 13.4. Audit Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-ADM-A001 | Admin action logged | Log created |
| TC-ADM-A002 | Query by action | Filtered results |
| TC-ADM-A003 | Query by actor | Filtered results |

---

*Document Version: 1.0 | Last Updated: 2025-12-22 | Status: Draft*
