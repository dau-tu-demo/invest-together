# MODULE 01: AUTHENTICATION & AUTHORIZATION

| **Module** | Authentication & Authorization |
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
7. [Security Requirements](#7-security-requirements)
8. [Error Handling](#8-error-handling)
9. [Test Cases](#9-test-cases)
10. [Dependencies](#10-dependencies)

---

## 1. TỔNG QUAN MODULE

### 1.1. Mục đích
Module Authentication & Authorization chịu trách nhiệm:
- Xác thực người dùng (Authentication)
- Phân quyền truy cập (Authorization)
- Quản lý session và token
- Bảo mật thông tin đăng nhập

### 1.2. Phạm vi
- Đăng ký tài khoản mới
- Đăng nhập bằng email/password
- Đăng nhập bằng social (Google, Facebook, Apple) - Phase 2
- JWT token management
- Refresh token mechanism
- Logout và session invalidation
- Password reset
- 2FA (Two-Factor Authentication) - Phase 2

### 1.3. Actors
| Actor | Mô tả |
|-------|-------|
| Guest | Người chưa đăng nhập |
| User | Người dùng đã đăng nhập |
| Admin | Quản trị viên hệ thống |

---

## 2. USE CASES

### UC-AUTH-001: Đăng ký tài khoản

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-AUTH-001 |
| **Name** | Register User Account |
| **Actor** | Guest |
| **Priority** | P0 |
| **Precondition** | Email chưa được đăng ký |
| **Postcondition** | Tài khoản được tạo với status PENDING_VERIFICATION |

**Main Flow:**
1. Guest nhập email, password, full name
2. System validate email format
3. System check email chưa tồn tại
4. System hash password với bcrypt
5. System tạo user mới
6. System gửi email verification
7. System trả về success response

**Alternative Flow:**
- 2a. Email format không hợp lệ → Return error ERR_INVALID_EMAIL
- 3a. Email đã tồn tại → Return error ERR_EMAIL_EXISTS

---

### UC-AUTH-002: Xác thực Email

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-AUTH-002 |
| **Name** | Verify Email |
| **Actor** | Guest (với link từ email) |
| **Priority** | P0 |
| **Precondition** | User có token verification hợp lệ |
| **Postcondition** | Account status → ACTIVE |

**Main Flow:**
1. Guest click link verification trong email
2. System validate token
3. System check token chưa expired (24h)
4. System update status → ACTIVE
5. System redirect đến login page

**Alternative Flow:**
- 2a. Token không hợp lệ → Error page
- 3a. Token đã expired → Resend verification option

---

### UC-AUTH-003: Đăng nhập

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-AUTH-003 |
| **Name** | User Login |
| **Actor** | Guest |
| **Priority** | P0 |
| **Precondition** | Account tồn tại và ACTIVE |
| **Postcondition** | User nhận được JWT tokens |

**Main Flow:**
1. Guest nhập email và password
2. System validate credentials
3. System check account status = ACTIVE
4. System generate access token (15 mins)
5. System generate refresh token (7 days)
6. System log login event
7. System trả về tokens

**Alternative Flow:**
- 2a. Credentials không đúng → ERR_INVALID_CREDENTIALS
- 3a. Account SUSPENDED → ERR_ACCOUNT_SUSPENDED
- 3b. Account PENDING_VERIFICATION → ERR_EMAIL_NOT_VERIFIED

---

### UC-AUTH-004: Refresh Token

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-AUTH-004 |
| **Name** | Refresh Access Token |
| **Actor** | User |
| **Priority** | P0 |
| **Precondition** | Refresh token hợp lệ |
| **Postcondition** | New access token được cấp |

**Main Flow:**
1. Client gửi refresh token
2. System validate refresh token
3. System check token chưa bị revoked
4. System generate new access token
5. (Optional) Rotate refresh token
6. System trả về new tokens

**Alternative Flow:**
- 2a/3a. Token invalid/revoked → ERR_INVALID_REFRESH_TOKEN

---

### UC-AUTH-005: Đăng xuất

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-AUTH-005 |
| **Name** | User Logout |
| **Actor** | User |
| **Priority** | P0 |
| **Precondition** | User đã đăng nhập |
| **Postcondition** | Session bị invalidate |

**Main Flow:**
1. User request logout
2. System invalidate refresh token
3. System add access token to blacklist (Redis)
4. System clear session data
5. System trả về success

---

### UC-AUTH-006: Quên mật khẩu

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-AUTH-006 |
| **Name** | Forgot Password |
| **Actor** | Guest |
| **Priority** | P1 |
| **Precondition** | Email tồn tại trong hệ thống |
| **Postcondition** | Reset token được gửi qua email |

**Main Flow:**
1. Guest nhập email
2. System check email exists
3. System generate reset token (1 hour expiry)
4. System gửi email với reset link
5. System trả về success (không leak thông tin)

**Alternative Flow:**
- 2a. Email không tồn tại → Vẫn trả success (security)

---

### UC-AUTH-007: Đặt lại mật khẩu

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-AUTH-007 |
| **Name** | Reset Password |
| **Actor** | Guest (với reset token) |
| **Priority** | P1 |
| **Precondition** | Reset token hợp lệ |
| **Postcondition** | Password được update |

**Main Flow:**
1. Guest click reset link với token
2. System validate token
3. Guest nhập new password (2 lần)
4. System validate password strength
5. System hash và update password
6. System invalidate all existing sessions
7. System trả về success

---

### UC-AUTH-008: Đổi mật khẩu

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-AUTH-008 |
| **Name** | Change Password |
| **Actor** | User |
| **Priority** | P1 |
| **Precondition** | User đã đăng nhập |
| **Postcondition** | Password được update |

**Main Flow:**
1. User nhập current password
2. User nhập new password (2 lần)
3. System verify current password
4. System validate new password strength
5. System hash và update password
6. (Optional) Logout other sessions
7. System trả về success

---

## 3. DATA MODELS

### 3.1. Authentication Token

```python
class AuthToken:
    """JWT Token pair"""
    access_token: str          # JWT, 15 mins expiry
    refresh_token: str         # UUID, 7 days expiry  
    token_type: str = "Bearer"
    expires_in: int            # seconds
    refresh_expires_in: int    # seconds
```

### 3.2. Token Payload (JWT Claims)

```python
class JWTPayload:
    sub: str                   # User ID
    email: str                 # User email
    role: str                  # UserRole enum
    iat: int                   # Issued at (timestamp)
    exp: int                   # Expiry (timestamp)
    jti: str                   # JWT ID (unique identifier)
```

### 3.3. Refresh Token Storage

```python
class RefreshTokenRecord:
    id: str                    # Token ID (UUID)
    user_id: str               # Owner
    token_hash: str            # Hashed token value
    device_info: str           # Device fingerprint
    ip_address: str            # Client IP
    created_at: datetime
    expires_at: datetime
    revoked_at: Optional[datetime]
    revoked_reason: Optional[str]
```

### 3.4. Password Reset Token

```python
class PasswordResetToken:
    id: str
    user_id: str
    token_hash: str
    created_at: datetime
    expires_at: datetime       # 1 hour from creation
    used_at: Optional[datetime]
```

### 3.5. Login History

```python
class LoginHistory:
    id: str
    user_id: str
    ip_address: str
    user_agent: str
    device_type: str           # MOBILE, WEB, DESKTOP
    location: Optional[str]    # Geo location
    success: bool
    failure_reason: Optional[str]
    created_at: datetime
```

---

## 4. API SPECIFICATIONS

### 4.1. POST /api/v1/auth/register

**Đăng ký tài khoản mới**

**Request:**
```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecureP@ss123",
  "full_name": "Nguyen Van A",
  "phone": "0901234567",
  "date_of_birth": "1990-01-15",
  "role": "ADULT"
}
```

**Request Schema:**
| Field | Type | Required | Validation |
|-------|------|----------|------------|
| email | string | Yes | Valid email format |
| password | string | Yes | Min 8 chars, 1 uppercase, 1 number, 1 special |
| full_name | string | Yes | 2-100 characters |
| phone | string | No | Vietnamese phone format |
| date_of_birth | date | No | Must be in past |
| role | enum | No | ADULT (default), PARENT |

**Response - Success (201):**
```json
{
  "success": true,
  "data": {
    "user_id": "uuid-xxx",
    "email": "user@example.com",
    "full_name": "Nguyen Van A",
    "role": "ADULT",
    "status": "PENDING_VERIFICATION",
    "created_at": "2025-12-22T10:00:00Z"
  },
  "message": "Registration successful. Please verify your email.",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

**Response - Error (400):**
```json
{
  "success": false,
  "error": {
    "code": "ERR_EMAIL_EXISTS",
    "message": "Email already registered",
    "details": {
      "email": "user@example.com"
    }
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

**Error Codes:**
| Code | HTTP Status | Description |
|------|-------------|-------------|
| ERR_INVALID_EMAIL | 400 | Email format không hợp lệ |
| ERR_EMAIL_EXISTS | 400 | Email đã được đăng ký |
| ERR_WEAK_PASSWORD | 400 | Password không đủ mạnh |
| ERR_INVALID_PHONE | 400 | Phone format không hợp lệ |
| ERR_INVALID_DOB | 400 | Date of birth không hợp lệ |

---

### 4.2. POST /api/v1/auth/verify-email

**Xác thực email**

**Request:**
```http
POST /api/v1/auth/verify-email
Content-Type: application/json

{
  "token": "verification-token-xxx"
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "user_id": "uuid-xxx",
    "email": "user@example.com",
    "status": "ACTIVE"
  },
  "message": "Email verified successfully",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

**Error Codes:**
| Code | HTTP Status | Description |
|------|-------------|-------------|
| ERR_INVALID_TOKEN | 400 | Token không hợp lệ |
| ERR_TOKEN_EXPIRED | 400 | Token đã hết hạn |
| ERR_ALREADY_VERIFIED | 400 | Email đã được xác thực |

---

### 4.3. POST /api/v1/auth/resend-verification

**Gửi lại email xác thực**

**Request:**
```http
POST /api/v1/auth/resend-verification
Content-Type: application/json

{
  "email": "user@example.com"
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "message": "Verification email sent",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

**Rate Limit:** Max 3 requests per hour per email

---

### 4.4. POST /api/v1/auth/login

**Đăng nhập**

**Request:**
```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecureP@ss123",
  "device_info": {
    "device_id": "device-uuid",
    "device_type": "MOBILE",
    "device_name": "iPhone 15",
    "os_version": "iOS 17.0"
  }
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "refresh_token": "refresh-token-uuid-xxx",
    "token_type": "Bearer",
    "expires_in": 900,
    "refresh_expires_in": 604800,
    "user": {
      "id": "uuid-xxx",
      "email": "user@example.com",
      "full_name": "Nguyen Van A",
      "role": "ADULT",
      "status": "ACTIVE"
    }
  },
  "message": "Login successful",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

**Error Codes:**
| Code | HTTP Status | Description |
|------|-------------|-------------|
| ERR_INVALID_CREDENTIALS | 401 | Email hoặc password sai |
| ERR_ACCOUNT_SUSPENDED | 403 | Tài khoản bị khóa |
| ERR_EMAIL_NOT_VERIFIED | 403 | Email chưa xác thực |
| ERR_TOO_MANY_ATTEMPTS | 429 | Quá nhiều lần thử |

---

### 4.5. POST /api/v1/auth/refresh

**Refresh access token**

**Request:**
```http
POST /api/v1/auth/refresh
Content-Type: application/json

{
  "refresh_token": "refresh-token-uuid-xxx"
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "refresh_token": "new-refresh-token-uuid",
    "token_type": "Bearer",
    "expires_in": 900,
    "refresh_expires_in": 604800
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

**Error Codes:**
| Code | HTTP Status | Description |
|------|-------------|-------------|
| ERR_INVALID_REFRESH_TOKEN | 401 | Token không hợp lệ |
| ERR_TOKEN_REVOKED | 401 | Token đã bị thu hồi |

---

### 4.6. POST /api/v1/auth/logout

**Đăng xuất**

**Request:**
```http
POST /api/v1/auth/logout
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "refresh_token": "refresh-token-uuid-xxx",
  "logout_all_devices": false
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "message": "Logged out successfully",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 4.7. POST /api/v1/auth/forgot-password

**Quên mật khẩu**

**Request:**
```http
POST /api/v1/auth/forgot-password
Content-Type: application/json

{
  "email": "user@example.com"
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "message": "If the email exists, a reset link has been sent",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

**Note:** Response giống nhau dù email có tồn tại hay không (security)

---

### 4.8. POST /api/v1/auth/reset-password

**Đặt lại mật khẩu**

**Request:**
```http
POST /api/v1/auth/reset-password
Content-Type: application/json

{
  "token": "reset-token-xxx",
  "new_password": "NewSecureP@ss456"
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "message": "Password reset successfully",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

**Error Codes:**
| Code | HTTP Status | Description |
|------|-------------|-------------|
| ERR_INVALID_RESET_TOKEN | 400 | Token không hợp lệ |
| ERR_TOKEN_EXPIRED | 400 | Token đã hết hạn |
| ERR_WEAK_PASSWORD | 400 | Password không đủ mạnh |

---

### 4.9. POST /api/v1/auth/change-password

**Đổi mật khẩu (authenticated)**

**Request:**
```http
POST /api/v1/auth/change-password
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "current_password": "OldPassword123",
  "new_password": "NewPassword456",
  "logout_other_devices": true
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "message": "Password changed successfully",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 4.10. GET /api/v1/auth/sessions

**Lấy danh sách sessions đang active**

**Request:**
```http
GET /api/v1/auth/sessions
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "sessions": [
      {
        "id": "session-uuid-1",
        "device_info": "iPhone 15 - iOS 17.0",
        "ip_address": "192.168.1.1",
        "location": "Ho Chi Minh City, VN",
        "last_active": "2025-12-22T10:00:00Z",
        "is_current": true
      },
      {
        "id": "session-uuid-2",
        "device_info": "Chrome - Windows 10",
        "ip_address": "192.168.1.2",
        "location": "Hanoi, VN",
        "last_active": "2025-12-21T15:30:00Z",
        "is_current": false
      }
    ]
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 4.11. DELETE /api/v1/auth/sessions/{session_id}

**Revoke một session cụ thể**

**Request:**
```http
DELETE /api/v1/auth/sessions/session-uuid-2
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "message": "Session revoked",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

## 5. WORKFLOWS

### 5.1. Registration Flow

```
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│  Guest  │───►│ POST/register│───►│ Validate    │───►│ Create User   │
└─────────┘    └─────────────┘    │ Input       │    │ (PENDING)     │
                                   └─────────────┘    └───────────────┘
                                                              │
                                                              ▼
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│  User   │◄───│ Login       │◄───│ Verify Email│◄───│ Send Email    │
│ (ACTIVE)│    │ Available   │    │ Link Click  │    │ with Token    │
└─────────┘    └─────────────┘    └─────────────┘    └───────────────┘
```

### 5.2. Login Flow

```
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│  Guest  │───►│ POST /login │───►│ Validate    │───►│ Check Account │
└─────────┘    └─────────────┘    │ Credentials │    │ Status        │
                                   └─────────────┘    └───────────────┘
                                                              │
                                         ┌────────────────────┼────────────────────┐
                                         │                    │                    │
                                         ▼                    ▼                    ▼
                                   ┌───────────┐       ┌───────────┐       ┌───────────┐
                                   │  ACTIVE   │       │ SUSPENDED │       │ PENDING   │
                                   │           │       │           │       │ VERIFY    │
                                   └─────┬─────┘       └─────┬─────┘       └─────┬─────┘
                                         │                   │                   │
                                         ▼                   ▼                   ▼
                                   ┌───────────┐       ┌───────────┐       ┌───────────┐
                                   │ Generate  │       │ Return    │       │ Return    │
                                   │ Tokens    │       │ Error 403 │       │ Error 403 │
                                   └───────────┘       └───────────┘       └───────────┘
```

### 5.3. Token Refresh Flow

```
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│  Client │───►│ Access Token│───►│ Token       │───►│ Return 401    │
│         │    │ Expired     │    │ Validation  │    │ Unauthorized  │
└─────────┘    └─────────────┘    │ Failed      │    └───────────────┘
                                   └─────────────┘
                                         │
                                         ▼
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│  Client │◄───│ New Tokens  │◄───│ Validate    │◄───│ POST /refresh │
│         │    │ Returned    │    │ Refresh Tok │    │ with Refresh  │
└─────────┘    └─────────────┘    └─────────────┘    └───────────────┘
```

### 5.4. Password Reset Flow

```
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│  Guest  │───►│ POST        │───►│ Generate    │───►│ Send Email    │
│         │    │ /forgot-pwd │    │ Reset Token │    │ with Link     │
└─────────┘    └─────────────┘    └─────────────┘    └───────────────┘
                                                              │
                                                              ▼
┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌───────────────┐
│  Guest  │◄───│ Password    │◄───│ POST        │◄───│ Click Reset   │
│ Can Login    │ Updated     │    │ /reset-pwd  │    │ Link          │
└─────────┘    └─────────────┘    └─────────────┘    └───────────────┘
```

---

## 6. BUSINESS RULES

### 6.1. Password Requirements
| Rule | Description |
|------|-------------|
| BR-AUTH-001 | Password tối thiểu 8 ký tự |
| BR-AUTH-002 | Password phải có ít nhất 1 chữ hoa |
| BR-AUTH-003 | Password phải có ít nhất 1 số |
| BR-AUTH-004 | Password phải có ít nhất 1 ký tự đặc biệt |
| BR-AUTH-005 | Password không được chứa email hoặc tên |
| BR-AUTH-006 | Password không được trùng 5 passwords gần nhất |

### 6.2. Token Expiry
| Rule | Description |
|------|-------------|
| BR-AUTH-010 | Access token expired sau 15 phút |
| BR-AUTH-011 | Refresh token expired sau 7 ngày |
| BR-AUTH-012 | Verification token expired sau 24 giờ |
| BR-AUTH-013 | Password reset token expired sau 1 giờ |

### 6.3. Security Rules
| Rule | Description |
|------|-------------|
| BR-AUTH-020 | Lock account sau 5 lần login sai liên tiếp (15 phút) |
| BR-AUTH-021 | Max 3 email verification requests per hour |
| BR-AUTH-022 | Max 3 password reset requests per hour |
| BR-AUTH-023 | Refresh token rotation enabled by default |
| BR-AUTH-024 | Session invalidation khi đổi password |

### 6.4. Child Account Rules
| Rule | Description |
|------|-------------|
| BR-AUTH-030 | Child accounts (7-17) phải có parent_id |
| BR-AUTH-031 | Child không thể tự đăng ký, phải được parent tạo |
| BR-AUTH-032 | Child login có thể bị parent disable |
| BR-AUTH-033 | Parent có thể đặt thời gian login allowed cho child |

---

## 7. SECURITY REQUIREMENTS

### 7.1. Password Storage
- Hash password với bcrypt (cost factor = 12)
- Never store plain-text passwords
- Never log passwords (kể cả hashed)

### 7.2. Token Security
- Access token: JWT signed với RS256
- Refresh token: Stored hashed in database
- JTI (JWT ID) unique per token
- Token blacklist trong Redis (cho revoked tokens)

### 7.3. Transport Security
- HTTPS required cho tất cả endpoints
- HSTS header enabled
- No sensitive data in URL query params

### 7.4. Rate Limiting
| Endpoint | Rate Limit |
|----------|------------|
| POST /login | 10 requests / minute / IP |
| POST /register | 5 requests / minute / IP |
| POST /forgot-password | 3 requests / hour / email |
| POST /resend-verification | 3 requests / hour / email |

### 7.5. Audit Logging
Log các events:
- Login attempts (success/failure)
- Token refresh
- Password changes
- Session revocations
- Account status changes

---

## 8. ERROR HANDLING

### 8.1. Error Code Reference

| Code | HTTP Status | Description |
|------|-------------|-------------|
| ERR_INVALID_EMAIL | 400 | Email format không hợp lệ |
| ERR_EMAIL_EXISTS | 400 | Email đã được đăng ký |
| ERR_WEAK_PASSWORD | 400 | Password không đủ mạnh |
| ERR_PASSWORD_MISMATCH | 400 | Password confirm không khớp |
| ERR_INVALID_CREDENTIALS | 401 | Email hoặc password sai |
| ERR_INVALID_TOKEN | 401 | Token không hợp lệ |
| ERR_TOKEN_EXPIRED | 401 | Token đã hết hạn |
| ERR_TOKEN_REVOKED | 401 | Token đã bị thu hồi |
| ERR_ACCOUNT_SUSPENDED | 403 | Tài khoản bị khóa |
| ERR_EMAIL_NOT_VERIFIED | 403 | Email chưa xác thực |
| ERR_ALREADY_VERIFIED | 400 | Email đã xác thực |
| ERR_TOO_MANY_ATTEMPTS | 429 | Quá nhiều lần thử |
| ERR_RATE_LIMITED | 429 | Request bị rate limit |

### 8.2. Error Response Format

```json
{
  "success": false,
  "error": {
    "code": "ERR_CODE",
    "message": "Human readable message",
    "details": {
      "field": "specific field info"
    }
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

## 9. TEST CASES

### 9.1. Registration Tests

| TC-ID | Description | Input | Expected Output |
|-------|-------------|-------|-----------------|
| TC-AUTH-R001 | Register với valid data | Valid email, password, name | 201, User created |
| TC-AUTH-R002 | Register với email tồn tại | Existing email | 400, ERR_EMAIL_EXISTS |
| TC-AUTH-R003 | Register với invalid email | "invalid-email" | 400, ERR_INVALID_EMAIL |
| TC-AUTH-R004 | Register với weak password | "123456" | 400, ERR_WEAK_PASSWORD |
| TC-AUTH-R005 | Register thiếu required fields | Missing full_name | 400, Validation error |

### 9.2. Login Tests

| TC-ID | Description | Input | Expected Output |
|-------|-------------|-------|-----------------|
| TC-AUTH-L001 | Login với valid credentials | Correct email/password | 200, Tokens returned |
| TC-AUTH-L002 | Login với wrong password | Wrong password | 401, ERR_INVALID_CREDENTIALS |
| TC-AUTH-L003 | Login với unknown email | Non-existent email | 401, ERR_INVALID_CREDENTIALS |
| TC-AUTH-L004 | Login với suspended account | Suspended account | 403, ERR_ACCOUNT_SUSPENDED |
| TC-AUTH-L005 | Login với unverified email | Unverified account | 403, ERR_EMAIL_NOT_VERIFIED |
| TC-AUTH-L006 | Login sau 5 lần sai | 6th failed attempt | 429, ERR_TOO_MANY_ATTEMPTS |

### 9.3. Token Tests

| TC-ID | Description | Input | Expected Output |
|-------|-------------|-------|-----------------|
| TC-AUTH-T001 | Refresh với valid token | Valid refresh token | 200, New tokens |
| TC-AUTH-T002 | Refresh với expired token | Expired refresh token | 401, ERR_TOKEN_EXPIRED |
| TC-AUTH-T003 | Refresh với revoked token | Revoked refresh token | 401, ERR_TOKEN_REVOKED |
| TC-AUTH-T004 | Access API với expired access | Expired access token | 401, Unauthorized |

### 9.4. Password Tests

| TC-ID | Description | Input | Expected Output |
|-------|-------------|-------|-----------------|
| TC-AUTH-P001 | Reset password flow | Valid reset token | 200, Password updated |
| TC-AUTH-P002 | Reset với expired token | Expired reset token | 400, ERR_TOKEN_EXPIRED |
| TC-AUTH-P003 | Change password | Correct current, valid new | 200, Password changed |
| TC-AUTH-P004 | Change với wrong current | Wrong current password | 400, ERR_INVALID_CREDENTIALS |

---

## 10. DEPENDENCIES

### 10.1. Internal Dependencies
- User Module (user creation, status management)
- Notification Module (email sending)
- Cache Service (Redis for token blacklist)

### 10.2. External Dependencies
| Dependency | Purpose |
|------------|---------|
| bcrypt | Password hashing |
| PyJWT | JWT token handling |
| Redis | Token blacklist, rate limiting |
| SMTP/SendGrid | Email delivery |

### 10.3. Configuration
```yaml
auth:
  jwt:
    secret_key: ${JWT_SECRET}
    algorithm: RS256
    access_token_expire_minutes: 15
    refresh_token_expire_days: 7
  
  password:
    min_length: 8
    require_uppercase: true
    require_number: true
    require_special: true
    bcrypt_rounds: 12
    history_count: 5
  
  rate_limit:
    login_max_attempts: 5
    login_lockout_minutes: 15
    verification_max_per_hour: 3
    reset_max_per_hour: 3
```

---

*Document Version: 1.0 | Last Updated: 2025-12-22 | Status: Draft*
