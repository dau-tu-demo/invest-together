# SMARTVEST - MASTER REQUIREMENTS DOCUMENT

| **Dự án** | **INVEST TOGETHER (SmartVest)** |
| :--- | :--- |
| **Phiên bản** | 2.0 (Detailed Technical Requirements) |
| **Ngày cập nhật** | 22/12/2025 |
| **Trạng thái** | Active Development |

---

## 📋 MỤC LỤC TÀI LIỆU REQUIREMENTS

Bộ requirements được chia thành các module độc lập, mỗi module có tài liệu riêng với đầy đủ thông tin về API, workflow, data models, và test cases.

---

## 📁 DANH SÁCH CÁC MODULE

### 1. [Module 01: Authentication & Authorization](./01-AUTH-MODULE.md)
- User registration & login
- OAuth2 / JWT implementation
- Role-based access control (RBAC)
- Session management
- Password reset & recovery

### 2. [Module 02: User Management](./02-USER-MODULE.md)
- User profile CRUD
- Parent-child relationship management
- User settings & preferences
- Account status management
- Soft delete & account recovery

### 3. [Module 03: Broker Integration](./03-BROKER-MODULE.md)
- Multi-broker connection (TCBS, SSI, VNDirect)
- OAuth2 authentication with brokers
- Portfolio synchronization
- Market data integration
- Order execution

### 4. [Module 04: Group Investing](./04-GROUP-MODULE.md)
- Group CRUD operations
- Membership management
- Voting mechanisms (Unanimous, Majority, Follow Leader)
- Group settings & configurations
- Group chat integration

### 5. [Module 05: Order Management](./05-ORDER-MODULE.md)
- Order creation & validation
- Group order workflow
- Smart allocation algorithms
- Order execution engine
- Order status tracking

### 6. [Module 06: Virtual Ledger](./06-LEDGER-MODULE.md)
- Virtual position tracking
- Ownership allocation
- Transfer between users
- Gift functionality (Lì xì)
- Ledger reconciliation

### 7. [Module 07: Family Investing](./07-FAMILY-MODULE.md)
- Kids mode interface
- Parent approval workflow
- Daily limits & restrictions
- Blacklist management
- Gamification features

### 8. [Module 08: Notifications](./08-NOTIFICATION-MODULE.md)
- Push notifications
- In-app notifications
- Email notifications
- SMS notifications
- Notification preferences

### 9. [Module 09: AI Intelligence](./09-AI-MODULE.md)
- Analyst Agent (ML/ARIMA)
- Reporter Agent (SLM)
- Advisor Agent (LLM)
- Multi-agent orchestration
- Risk assessment

### 10. [Module 10: Admin & Operations](./10-ADMIN-MODULE.md)
- System monitoring
- User management (admin)
- Audit logs
- Configuration management
- Health checks

---

## 🏗️ KIẾN TRÚC TỔNG QUAN

```
┌──────────────────────────────────────────────────────────────────┐
│                        Mobile App (Flutter)                       │
├──────────────────────────────────────────────────────────────────┤
│                         API Gateway                               │
├──────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌──────────┐│
│  │    Auth     │  │    User     │  │   Broker    │  │   Group  ││
│  │   Service   │  │   Service   │  │   Service   │  │  Service ││
│  └─────────────┘  └─────────────┘  └─────────────┘  └──────────┘│
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌──────────┐│
│  │   Order     │  │   Ledger    │  │   Family    │  │    AI    ││
│  │   Service   │  │   Service   │  │   Service   │  │  Service ││
│  └─────────────┘  └─────────────┘  └─────────────┘  └──────────┘│
├──────────────────────────────────────────────────────────────────┤
│                    Infrastructure Layer                           │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌──────────┐│
│  │ PostgreSQL  │  │    Redis    │  │  Broker     │  │  Message ││
│  │     DB      │  │    Cache    │  │  Adapters   │  │   Queue  ││
│  └─────────────┘  └─────────────┘  └─────────────┘  └──────────┘│
└──────────────────────────────────────────────────────────────────┘
```

---

## 📊 PHÂN LOẠI REQUIREMENT

### Ưu tiên (Priority)
- **P0 - Critical**: Must have cho MVP
- **P1 - High**: Important cho production
- **P2 - Medium**: Nice to have
- **P3 - Low**: Future enhancement

### Trạng thái (Status)
- **Draft**: Đang viết
- **Review**: Đang review
- **Approved**: Đã approved
- **Implemented**: Đã implement
- **Tested**: Đã test

---

## 📝 CONVENTIONS & STANDARDS

### API Conventions
- RESTful design principles
- Base URL: `/api/v1`
- Response wrapper: `ApiResponse`
- HTTP status codes: 200, 201, 400, 401, 403, 404, 500
- Pagination: cursor-based

### Naming Conventions
- Endpoints: kebab-case (`/user-profiles`)
- Parameters: snake_case (`user_id`)
- JSON fields: snake_case
- Enums: UPPER_SNAKE_CASE

### Error Response Format
```json
{
  "success": false,
  "error": {
    "code": "ERR_USER_NOT_FOUND",
    "message": "User with ID xxx not found",
    "details": {}
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

### Success Response Format
```json
{
  "success": true,
  "data": {},
  "message": "Operation successful",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

## 🔗 CROSS-MODULE DEPENDENCIES

```
AUTH ──────────────► USER ◄───────────── FAMILY
  │                   │ │                   │
  │                   │ │                   │
  ▼                   ▼ │                   ▼
BROKER ◄────────── GROUP ────────────► ORDER
  │                   │                   │
  │                   │                   │
  ▼                   ▼                   ▼
LEDGER ◄──────────────────────────────────┘
  │
  ▼
AI INTELLIGENCE
```

---

## 📅 ROADMAP TÍCH HỢP

| Phase | Timeline | Modules | Goals |
|-------|----------|---------|-------|
| **Phase 1** | Month 1-2 | Auth, User, Broker (Mock) | Core infrastructure |
| **Phase 2** | Month 2-3 | Group, Order, Ledger | Group investing MVP |
| **Phase 3** | Month 3-4 | Family, Notification | Family investing |
| **Phase 4** | Month 4-5 | Broker (Real), AI | Production ready |
| **Phase 5** | Month 5-6 | Admin, Analytics | Operations & scale |

---

## 📚 THAM KHẢO

- [Product Requirement Document (PRD)](../# PRODUCT REQUIREMENT DOCUMENT (PRD).md)
- [Architecture Decision Records](./ADR/)
- [API Documentation](./api-docs/)
- [Database Schema](./database-schema/)

---

*Tài liệu này là entry point cho toàn bộ hệ thống requirements. Mỗi module có tài liệu riêng với đầy đủ chi tiết.*
