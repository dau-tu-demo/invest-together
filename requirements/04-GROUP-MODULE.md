# MODULE 04: GROUP INVESTING

| **Module** | Group Investing |
| :--- | :--- |
| **Version** | 1.0 |
| **Status** | Draft |
| **Priority** | P0 - Critical |
| **Owner** | Backend Team |

---

## 📋 MỤC LỤC

1. [Tổng quan Module](#1-tổng-quan-module)
2. [Group Types & Voting](#2-group-types--voting)
3. [Use Cases](#3-use-cases)
4. [Data Models](#4-data-models)
5. [API Specifications](#5-api-specifications)
6. [Voting Workflows](#6-voting-workflows)
7. [Business Rules](#7-business-rules)
8. [Error Handling](#8-error-handling)
9. [Test Cases](#9-test-cases)

---

## 1. TỔNG QUAN MODULE

### 1.1. Mục đích
Module Group Investing cho phép nhiều người dùng cùng tham gia đầu tư:
- Tạo và quản lý nhóm đầu tư
- Cơ chế bỏ phiếu cho quyết định đầu tư
- Phân bổ vốn thông minh
- Chat và thảo luận trong nhóm

### 1.2. Core Concept

```
┌─────────────────────────────────────────────────────────────────┐
│                    Investment Group                              │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                     Members                                │  │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐       │  │
│  │  │ Member A│  │ Member B│  │ Member C│  │ Member D│       │  │
│  │  │  30%    │  │  30%    │  │  20%    │  │  20%    │       │  │
│  │  │ (TCBS)  │  │ (SSI)   │  │ (TCBS)  │  │ (Mock)  │       │  │
│  │  └─────────┘  └─────────┘  └─────────┘  └─────────┘       │  │
│  └───────────────────────────────────────────────────────────┘  │
│                              │                                   │
│                              ▼                                   │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                 Group Order Proposal                       │  │
│  │  Symbol: VNM | Total: 10,000,000 VND | Type: BUY          │  │
│  └───────────────────────────────────────────────────────────┘  │
│                              │                                   │
│                              ▼ Voting                            │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  A: ✓ Approve  B: ✓ Approve  C: ✗ Reject  D: ⏳ Pending   │  │
│  └───────────────────────────────────────────────────────────┘  │
│                              │                                   │
│                              ▼ Passed (Majority)                 │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │               Execution (Parallel)                         │  │
│  │  A: 3M → TCBS API  │  B: 3M → SSI API  │  D: 2M → Mock    │  │
│  │  (C rejected, excluded)                                    │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. GROUP TYPES & VOTING

### 2.1. Group Types

| Type | Use Case | Default Voting | Members | Description |
|------|----------|----------------|---------|-------------|
| **FRIENDS** | Social Squad | MAJORITY | 2-20 | Nhóm bạn bè đầu tư chung |
| **COUPLE** | Vợ chồng | UNANIMOUS | 2 | Đầu tư cặp đôi, cần 100% đồng thuận |
| **FAMILY** | Gia đình | FOLLOW_LEADER | 2-10 | Parent là leader, child follow |
| **COMMUNITY** | KOL & Followers | FOLLOW_LEADER | 2-1000 | Leader dẫn dắt, followers copy |

### 2.2. Voting Mechanisms

#### UNANIMOUS (Đồng thuận tuyệt đối)
```
Proposal → All members vote → 100% Approve → Execute
                            → Any Reject → Cancelled
```
- Tất cả thành viên phải approve
- 1 reject = proposal bị hủy
- Timeout: 24 hours (configurable)
- Sử dụng cho: COUPLE

#### MAJORITY (Đa số)
```
Proposal → Members vote → >50% Approve → Execute (excludes rejecters)
                        → ≤50% Approve → Cancelled
```
- Majority threshold configurable (default 50%)
- Members reject không tham gia lệnh
- Timeout: 24 hours (configurable)
- Sử dụng cho: FRIENDS

#### FOLLOW_LEADER (Theo Leader)
```
Leader Proposal → Auto-execute after veto window
              → Member veto within 30s → Excluded
```
- Leader tạo proposal → tự động execute sau veto window
- Members có 30 giây để veto (từ chối tham gia)
- Không cần approve, chỉ cần không veto
- Sử dụng cho: FAMILY, COMMUNITY

### 2.3. Allocation Methods

| Method | Description | Example |
|--------|-------------|---------|
| **EQUAL_AMOUNT** | Mỗi người góp đều | Order 10M, 4 người → mỗi người 2.5M |
| **EQUAL_PERCENT** | Mỗi người góp % NAV đều | Order 5% NAV, NAV khác nhau → số tiền khác |
| **CUSTOM** | Tự định nghĩa % | A: 40%, B: 30%, C: 20%, D: 10% |

---

## 3. USE CASES

### UC-GRP-001: Tạo nhóm đầu tư

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-GRP-001 |
| **Name** | Create Investment Group |
| **Actor** | User (ADULT/PARENT) |
| **Priority** | P0 |
| **Precondition** | User ACTIVE, có broker account linked |
| **Postcondition** | Group created, user becomes OWNER |

**Main Flow:**
1. User chọn loại group (FRIENDS/COUPLE/FAMILY/COMMUNITY)
2. User nhập tên và mô tả
3. System tạo default settings based on group type
4. User customize settings nếu cần
5. System tạo group, user becomes OWNER
6. System return group details

---

### UC-GRP-002: Mời thành viên

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-GRP-002 |
| **Name** | Invite Member |
| **Actor** | Group Owner/Leader |
| **Priority** | P0 |
| **Precondition** | Group exists, group không full |
| **Postcondition** | Invitation sent |

**Main Flow:**
1. Owner/Leader search user hoặc nhập email/phone
2. System validate user exists và eligible
3. System send invitation
4. Invitee receive notification
5. System track invitation status

**Invitation Methods:**
- By email
- By phone
- By user ID
- By invite link (generate shareable link)

---

### UC-GRP-003: Chấp nhận lời mời

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-GRP-003 |
| **Name** | Accept/Decline Invitation |
| **Actor** | Invited User |
| **Priority** | P0 |
| **Precondition** | Có pending invitation |
| **Postcondition** | User joined/declined |

**Main Flow (Accept):**
1. User view invitation details
2. User accept invitation
3. System validate user có broker account
4. User chọn broker account cho group
5. System add user as member
6. System notify group members

---

### UC-GRP-004: Link Broker Account cho Group

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-GRP-004 |
| **Name** | Link Broker to Group |
| **Actor** | Group Member |
| **Priority** | P0 |
| **Precondition** | User is group member, có broker account |
| **Postcondition** | Broker linked for this group |

**Note:** Mỗi user có thể dùng different broker accounts cho different groups.

---

### UC-GRP-005: Tạo đề xuất đầu tư

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-GRP-005 |
| **Name** | Create Investment Proposal |
| **Actor** | Group Member (based on permissions) |
| **Priority** | P0 |
| **Precondition** | User có quyền tạo proposal |
| **Postcondition** | Proposal created, voting started |

**Main Flow:**
1. User chọn symbol muốn trade
2. User chọn side (BUY/SELL)
3. User nhập total amount hoặc quantity
4. System calculate allocation per member
5. System validate buying power của members
6. User submit proposal
7. System create proposal, start voting

**Who Can Propose:**
| Group Type | Can Propose |
|------------|-------------|
| FRIENDS | All LEADER, MEMBER |
| COUPLE | Both members |
| FAMILY | PARENT (Leader) only |
| COMMUNITY | LEADER only |

---

### UC-GRP-006: Bỏ phiếu

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-GRP-006 |
| **Name** | Vote on Proposal |
| **Actor** | Group Member |
| **Priority** | P0 |
| **Precondition** | Active proposal exists |
| **Postcondition** | Vote recorded |

**Vote Options:**
- **APPROVE**: Đồng ý tham gia
- **REJECT**: Từ chối (không tham gia lệnh này)
- **VETO**: (FOLLOW_LEADER only) Từ chối trong veto window

---

### UC-GRP-007: Thực thi lệnh nhóm

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-GRP-007 |
| **Name** | Execute Group Order |
| **Actor** | System |
| **Priority** | P0 |
| **Precondition** | Proposal approved per voting mechanism |
| **Postcondition** | Orders placed at all participating members' brokers |

**Main Flow:**
1. Voting concluded → Proposal APPROVED
2. System determine participating members
3. System calculate final allocation
4. System send orders in parallel (< 500ms spread)
5. System track all order statuses
6. System notify members of results
7. System update virtual ledger

---

### UC-GRP-008: Hủy đề xuất

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-GRP-008 |
| **Name** | Cancel Proposal |
| **Actor** | Proposal Creator / Owner |
| **Priority** | P1 |
| **Precondition** | Proposal PENDING |
| **Postcondition** | Proposal CANCELLED |

---

### UC-GRP-009: Cập nhật Group Settings

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-GRP-009 |
| **Name** | Update Group Settings |
| **Actor** | Group Owner |
| **Priority** | P1 |
| **Precondition** | User is Owner |
| **Postcondition** | Settings updated |

**Updatable Settings:**
- Voting mechanism (requires all member consent for COUPLE)
- Majority threshold
- Veto window duration
- Allocation method
- Blacklist symbols
- Max position percent

---

### UC-GRP-010: Rời nhóm

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-GRP-010 |
| **Name** | Leave Group |
| **Actor** | Group Member |
| **Priority** | P0 |
| **Precondition** | User is member, không phải owner |
| **Postcondition** | User removed from group |

**Main Flow:**
1. User request leave
2. System check no pending proposals user involved
3. System settle user's virtual positions
4. System remove user
5. System adjust other members' allocation %
6. System notify group

---

### UC-GRP-011: Xóa nhóm

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-GRP-011 |
| **Name** | Dissolve Group |
| **Actor** | Group Owner |
| **Priority** | P1 |
| **Precondition** | User is Owner |
| **Postcondition** | Group dissolved, all settled |

**Main Flow:**
1. Owner request dissolve
2. System check no pending proposals
3. System settle all virtual positions
4. System notify all members
5. System archive group
6. System soft delete group

---

### UC-GRP-012: Set Daily Limit cho Child Member

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-GRP-012 |
| **Name** | Set Child Daily Limit |
| **Actor** | Parent (in FAMILY group) |
| **Priority** | P0 |
| **Precondition** | FAMILY group, user is parent |
| **Postcondition** | Daily limit set for child |

---

## 4. DATA MODELS

### 4.1. Group Entity

```python
class Group(AggregateRoot):
    """Investment Group aggregate root"""
    
    id: str                           # UUID
    name: str                         # 2-100 chars
    description: Optional[str]        # Max 500 chars
    group_type: GroupType             # FRIENDS, COUPLE, FAMILY, COMMUNITY
    
    # Owner
    owner_id: str                     # User ID
    
    # Members
    members: Dict[str, GroupMember]   # user_id -> GroupMember
    max_members: int                  # Based on group_type
    
    # Settings
    settings: GroupSettings
    
    # Status
    status: GroupStatus               # ACTIVE, PAUSED, DISSOLVED
    
    # Statistics
    total_proposals: int
    total_executed_orders: int
    total_traded_value: float
    
    # Metadata
    created_at: datetime
    updated_at: datetime
```

### 4.2. Group Member

```python
@dataclass
class GroupMember:
    """Member of a group"""
    
    user_id: str
    role: MemberRole                  # OWNER, LEADER, MEMBER, FOLLOWER, CHILD
    broker_account_id: Optional[str]  # Linked broker for this group
    
    # Allocation
    allocation_percent: float         # Default allocation %
    
    # Limits (for children)
    daily_limit: Optional[float]
    monthly_limit: Optional[float]
    
    # Status
    is_active: bool = True
    joined_at: datetime
    
    # Statistics
    total_participated: int = 0
    total_invested: float = 0
```

### 4.3. Group Settings

```python
@dataclass
class GroupSettings:
    """Configuration for a group"""
    
    # Voting
    voting_mechanism: VotingMechanism
    majority_threshold: float = 0.5   # For MAJORITY
    veto_window_seconds: int = 30     # For FOLLOW_LEADER
    proposal_timeout_hours: int = 24
    
    # Allocation
    allocation_method: AllocationMethod
    
    # Requirements
    require_broker_link: bool = True
    
    # Risk Management
    blacklist_symbols: List[str] = []
    max_position_percent: float = 0.2 # Max 20% per position
    max_single_order: float = 100_000_000  # Max 100M per order
    
    # Defaults based on type
    @classmethod
    def default_for_type(cls, group_type: GroupType) -> "GroupSettings":
        if group_type == GroupType.COUPLE:
            return cls(
                voting_mechanism=VotingMechanism.UNANIMOUS,
                allocation_method=AllocationMethod.EQUAL_PERCENT
            )
        elif group_type == GroupType.FAMILY:
            return cls(
                voting_mechanism=VotingMechanism.FOLLOW_LEADER,
                allocation_method=AllocationMethod.CUSTOM,
                veto_window_seconds=0  # No veto for family
            )
        elif group_type == GroupType.COMMUNITY:
            return cls(
                voting_mechanism=VotingMechanism.FOLLOW_LEADER,
                allocation_method=AllocationMethod.CUSTOM,
                veto_window_seconds=30
            )
        else:  # FRIENDS
            return cls(
                voting_mechanism=VotingMechanism.MAJORITY,
                allocation_method=AllocationMethod.EQUAL_AMOUNT
            )
```

### 4.4. Proposal Entity

```python
class Proposal(Entity):
    """Investment proposal for voting"""
    
    id: str
    group_id: str
    created_by: str                   # User ID
    
    # Trade Details
    symbol: str
    side: OrderSide                   # BUY, SELL
    order_type: OrderType
    price: Optional[float]            # For LIMIT
    
    # Amount
    total_amount: float               # Total VND
    total_quantity: Optional[int]     # If by quantity
    
    # Allocation
    allocations: Dict[str, ProposalAllocation]  # user_id -> allocation
    
    # Voting
    votes: Dict[str, Vote]            # user_id -> vote
    
    # Status
    status: ProposalStatus
    
    # Timing
    created_at: datetime
    expires_at: datetime              # Voting deadline
    executed_at: Optional[datetime]
    
    # Results
    execution_results: List[OrderResult]
```

### 4.5. Proposal Allocation

```python
@dataclass
class ProposalAllocation:
    """Allocation for a member in a proposal"""
    
    user_id: str
    broker_account_id: str
    
    # Allocation
    percent: float                    # % of total
    amount: float                     # VND amount
    quantity: int                     # Share quantity
    
    # Status
    status: AllocationStatus          # PENDING, EXECUTED, FAILED, SKIPPED
    
    # Execution Result
    order_id: Optional[str]
    filled_quantity: int = 0
    filled_amount: float = 0
    error: Optional[str]
```

### 4.6. Vote

```python
@dataclass
class Vote:
    """A member's vote on a proposal"""
    
    user_id: str
    vote_type: VoteType               # APPROVE, REJECT, VETO
    voted_at: datetime
    comment: Optional[str]            # Optional reason
```

### 4.7. Group Invitation

```python
@dataclass
class GroupInvitation:
    """Invitation to join a group"""
    
    id: str
    group_id: str
    group_name: str
    
    # Inviter
    invited_by: str                   # User ID
    invited_by_name: str
    
    # Invitee
    invitee_id: Optional[str]         # If existing user
    invitee_email: Optional[str]      # If by email
    invitee_phone: Optional[str]      # If by phone
    
    # Role offered
    role: MemberRole
    
    # Status
    status: InvitationStatus          # PENDING, ACCEPTED, DECLINED, EXPIRED
    
    # Timing
    created_at: datetime
    expires_at: datetime
    responded_at: Optional[datetime]
```

### 4.8. Enums

```python
class GroupType(str, Enum):
    FRIENDS = "FRIENDS"
    COUPLE = "COUPLE"
    FAMILY = "FAMILY"
    COMMUNITY = "COMMUNITY"

class GroupStatus(str, Enum):
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"
    DISSOLVED = "DISSOLVED"

class MemberRole(str, Enum):
    OWNER = "OWNER"
    LEADER = "LEADER"
    MEMBER = "MEMBER"
    FOLLOWER = "FOLLOWER"
    CHILD = "CHILD"

class VotingMechanism(str, Enum):
    UNANIMOUS = "UNANIMOUS"
    MAJORITY = "MAJORITY"
    FOLLOW_LEADER = "FOLLOW_LEADER"

class AllocationMethod(str, Enum):
    EQUAL_AMOUNT = "EQUAL_AMOUNT"
    EQUAL_PERCENT = "EQUAL_PERCENT"
    CUSTOM = "CUSTOM"

class ProposalStatus(str, Enum):
    PENDING = "PENDING"           # Voting in progress
    APPROVED = "APPROVED"         # Passed, executing
    REJECTED = "REJECTED"         # Voting failed
    EXECUTING = "EXECUTING"       # Orders being placed
    EXECUTED = "EXECUTED"         # All orders completed
    PARTIAL = "PARTIAL"           # Some orders failed
    CANCELLED = "CANCELLED"       # Cancelled by creator
    EXPIRED = "EXPIRED"           # Voting timed out

class VoteType(str, Enum):
    APPROVE = "APPROVE"
    REJECT = "REJECT"
    VETO = "VETO"                  # For FOLLOW_LEADER

class InvitationStatus(str, Enum):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    DECLINED = "DECLINED"
    EXPIRED = "EXPIRED"
```

---

## 5. API SPECIFICATIONS

### 5.1. POST /api/v1/groups

**Tạo nhóm mới**

**Request:**
```http
POST /api/v1/groups
Authorization: Bearer {access_token}
X-User-ID: user-uuid
Content-Type: application/json

{
  "name": "Investment Squad",
  "description": "Friends investing together",
  "group_type": "FRIENDS",
  "settings": {
    "voting_mechanism": "MAJORITY",
    "majority_threshold": 0.6,
    "allocation_method": "EQUAL_AMOUNT",
    "blacklist_symbols": ["ABC", "XYZ"]
  }
}
```

**Response - Success (201):**
```json
{
  "success": true,
  "data": {
    "id": "group-uuid",
    "name": "Investment Squad",
    "description": "Friends investing together",
    "group_type": "FRIENDS",
    "owner_id": "user-uuid",
    "status": "ACTIVE",
    "members": [
      {
        "user_id": "user-uuid",
        "role": "OWNER",
        "allocation_percent": 100,
        "is_active": true,
        "joined_at": "2025-12-22T10:00:00Z"
      }
    ],
    "settings": {
      "voting_mechanism": "MAJORITY",
      "majority_threshold": 0.6,
      "allocation_method": "EQUAL_AMOUNT",
      "veto_window_seconds": 30,
      "blacklist_symbols": ["ABC", "XYZ"],
      "max_position_percent": 0.2
    },
    "created_at": "2025-12-22T10:00:00Z"
  },
  "message": "Group created successfully",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.2. GET /api/v1/groups/{group_id}

**Lấy thông tin group**

**Request:**
```http
GET /api/v1/groups/group-uuid
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "id": "group-uuid",
    "name": "Investment Squad",
    "description": "Friends investing together",
    "group_type": "FRIENDS",
    "owner_id": "user-uuid",
    "status": "ACTIVE",
    "member_count": 4,
    "settings": {
      "voting_mechanism": "MAJORITY",
      "majority_threshold": 0.6,
      ...
    },
    "statistics": {
      "total_proposals": 15,
      "total_executed": 12,
      "total_traded_value": 150000000,
      "active_proposals": 1
    },
    "created_at": "2025-12-22T10:00:00Z",
    "updated_at": "2025-12-22T10:00:00Z"
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.3. GET /api/v1/groups/user/{user_id}

**Lấy danh sách groups của user**

**Request:**
```http
GET /api/v1/groups/user/user-uuid
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "groups": [
      {
        "id": "group-uuid-1",
        "name": "Investment Squad",
        "group_type": "FRIENDS",
        "my_role": "OWNER",
        "member_count": 4,
        "active_proposals": 1,
        "last_activity": "2025-12-22T10:00:00Z"
      },
      {
        "id": "group-uuid-2",
        "name": "Family Investment",
        "group_type": "FAMILY",
        "my_role": "LEADER",
        "member_count": 3,
        "active_proposals": 0,
        "last_activity": "2025-12-21T15:00:00Z"
      }
    ],
    "total": 2
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.4. POST /api/v1/groups/{group_id}/invite

**Mời thành viên**

**Request:**
```http
POST /api/v1/groups/group-uuid/invite
Authorization: Bearer {access_token}
X-User-ID: owner-uuid
Content-Type: application/json

{
  "invitee_email": "friend@example.com",
  "role": "MEMBER",
  "message": "Join our investment group!"
}
```

**Alternative - Invite by user_id:**
```json
{
  "invitee_id": "user-uuid",
  "role": "MEMBER"
}
```

**Response - Success (201):**
```json
{
  "success": true,
  "data": {
    "invitation_id": "inv-uuid",
    "group_id": "group-uuid",
    "invitee_email": "friend@example.com",
    "role": "MEMBER",
    "status": "PENDING",
    "expires_at": "2025-12-29T10:00:00Z"
  },
  "message": "Invitation sent",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.5. POST /api/v1/groups/{group_id}/invite/link

**Tạo invite link**

**Request:**
```http
POST /api/v1/groups/group-uuid/invite/link
Authorization: Bearer {access_token}
X-User-ID: owner-uuid
Content-Type: application/json

{
  "role": "MEMBER",
  "max_uses": 10,
  "expires_in_hours": 168
}
```

**Response - Success (201):**
```json
{
  "success": true,
  "data": {
    "invite_link": "https://smartvest.app/join/abc123xyz",
    "code": "abc123xyz",
    "max_uses": 10,
    "uses": 0,
    "expires_at": "2025-12-29T10:00:00Z"
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.6. GET /api/v1/groups/invitations

**Lấy pending invitations của user**

**Request:**
```http
GET /api/v1/groups/invitations
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "invitations": [
      {
        "id": "inv-uuid",
        "group_id": "group-uuid",
        "group_name": "Investment Squad",
        "group_type": "FRIENDS",
        "invited_by_name": "Nguyen Van A",
        "role": "MEMBER",
        "message": "Join our investment group!",
        "expires_at": "2025-12-29T10:00:00Z",
        "created_at": "2025-12-22T10:00:00Z"
      }
    ],
    "total": 1
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.7. POST /api/v1/groups/invitations/{invitation_id}/respond

**Respond to invitation**

**Request:**
```http
POST /api/v1/groups/invitations/inv-uuid/respond
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "accept": true,
  "broker_account_id": "broker-account-uuid"
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "group_id": "group-uuid",
    "role": "MEMBER",
    "joined_at": "2025-12-22T10:00:00Z"
  },
  "message": "Joined group successfully",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.8. POST /api/v1/groups/{group_id}/members

**Thêm member trực tiếp (Owner only)**

**Request:**
```http
POST /api/v1/groups/group-uuid/members
Authorization: Bearer {access_token}
X-User-ID: owner-uuid
Content-Type: application/json

{
  "user_id": "new-user-uuid",
  "role": "MEMBER"
}
```

---

### 5.9. DELETE /api/v1/groups/{group_id}/members/{user_id}

**Xóa member (Owner) hoặc rời nhóm (Member)**

**Request:**
```http
DELETE /api/v1/groups/group-uuid/members/member-uuid
Authorization: Bearer {access_token}
X-User-ID: requesting-user-uuid
```

**Response - Success (200):**
```json
{
  "success": true,
  "message": "Member removed from group",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.10. GET /api/v1/groups/{group_id}/members

**Lấy danh sách members**

**Request:**
```http
GET /api/v1/groups/group-uuid/members
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "members": [
      {
        "user_id": "user-uuid-1",
        "user_name": "Nguyen Van A",
        "avatar_url": "...",
        "role": "OWNER",
        "broker_account_id": "broker-uuid-1",
        "broker_type": "TCBS",
        "allocation_percent": 25,
        "is_active": true,
        "joined_at": "2025-12-01T10:00:00Z",
        "statistics": {
          "total_participated": 10,
          "total_invested": 50000000
        }
      },
      {
        "user_id": "user-uuid-2",
        "user_name": "Tran Van B",
        "avatar_url": "...",
        "role": "MEMBER",
        "broker_account_id": "broker-uuid-2",
        "broker_type": "SSI",
        "allocation_percent": 25,
        "is_active": true,
        "joined_at": "2025-12-05T10:00:00Z"
      }
    ],
    "total": 4
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.11. POST /api/v1/groups/{group_id}/members/{user_id}/link-broker

**Link broker account cho member**

**Request:**
```http
POST /api/v1/groups/group-uuid/members/user-uuid/link-broker
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "broker_account_id": "broker-account-uuid"
}
```

---

### 5.12. PUT /api/v1/groups/{group_id}/members/{user_id}/allocation

**Update member allocation**

**Request:**
```http
PUT /api/v1/groups/group-uuid/members/user-uuid/allocation
Authorization: Bearer {access_token}
X-User-ID: owner-uuid
Content-Type: application/json

{
  "allocation_percent": 30
}
```

**Note:** Tổng allocation của tất cả members phải = 100%

---

### 5.13. PUT /api/v1/groups/{group_id}/members/{user_id}/limits

**Set daily limit cho child member (FAMILY only)**

**Request:**
```http
PUT /api/v1/groups/group-uuid/members/child-uuid/limits
Authorization: Bearer {access_token}
X-User-ID: parent-uuid
Content-Type: application/json

{
  "daily_limit": 1000000,
  "monthly_limit": 10000000,
  "per_trade_limit": 500000
}
```

---

### 5.14. PUT /api/v1/groups/{group_id}/settings

**Update group settings**

**Request:**
```http
PUT /api/v1/groups/group-uuid/settings
Authorization: Bearer {access_token}
X-User-ID: owner-uuid
Content-Type: application/json

{
  "majority_threshold": 0.7,
  "veto_window_seconds": 60,
  "blacklist_symbols": ["ABC", "XYZ", "NEW"],
  "max_position_percent": 0.15
}
```

---

### 5.15. POST /api/v1/groups/{group_id}/proposals

**Tạo proposal đầu tư**

**Request:**
```http
POST /api/v1/groups/group-uuid/proposals
Authorization: Bearer {access_token}
X-User-ID: user-uuid
Content-Type: application/json

{
  "symbol": "VNM",
  "side": "BUY",
  "order_type": "LIMIT",
  "price": 78000,
  "total_amount": 10000000,
  "note": "Good entry point for VNM"
}
```

**Alternative - By Quantity:**
```json
{
  "symbol": "VNM",
  "side": "BUY",
  "order_type": "LIMIT",
  "price": 78000,
  "total_quantity": 100
}
```

**Response - Success (201):**
```json
{
  "success": true,
  "data": {
    "id": "proposal-uuid",
    "group_id": "group-uuid",
    "created_by": "user-uuid",
    "symbol": "VNM",
    "side": "BUY",
    "order_type": "LIMIT",
    "price": 78000,
    "total_amount": 10000000,
    "total_quantity": 128,
    "status": "PENDING",
    "allocations": [
      {
        "user_id": "user-uuid-1",
        "user_name": "Nguyen Van A",
        "percent": 25,
        "amount": 2500000,
        "quantity": 32,
        "broker_type": "TCBS"
      },
      {
        "user_id": "user-uuid-2",
        "user_name": "Tran Van B",
        "percent": 25,
        "amount": 2500000,
        "quantity": 32,
        "broker_type": "SSI"
      }
    ],
    "votes": {},
    "voting_mechanism": "MAJORITY",
    "majority_threshold": 0.6,
    "expires_at": "2025-12-23T10:00:00Z",
    "created_at": "2025-12-22T10:00:00Z"
  },
  "message": "Proposal created, voting started",
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.16. GET /api/v1/groups/{group_id}/proposals

**Lấy danh sách proposals**

**Request:**
```http
GET /api/v1/groups/group-uuid/proposals?status=PENDING
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "proposals": [
      {
        "id": "proposal-uuid",
        "symbol": "VNM",
        "side": "BUY",
        "total_amount": 10000000,
        "status": "PENDING",
        "votes_approve": 2,
        "votes_reject": 1,
        "votes_pending": 1,
        "my_vote": "APPROVE",
        "created_by_name": "Nguyen Van A",
        "expires_at": "2025-12-23T10:00:00Z",
        "created_at": "2025-12-22T10:00:00Z"
      }
    ],
    "total": 1
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.17. GET /api/v1/groups/{group_id}/proposals/{proposal_id}

**Lấy chi tiết proposal**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "id": "proposal-uuid",
    "group_id": "group-uuid",
    "created_by": "user-uuid",
    "created_by_name": "Nguyen Van A",
    "symbol": "VNM",
    "company_name": "Vietnam Dairy Products",
    "side": "BUY",
    "order_type": "LIMIT",
    "price": 78000,
    "current_price": 77800,
    "total_amount": 10000000,
    "total_quantity": 128,
    "status": "PENDING",
    "allocations": [...],
    "votes": {
      "user-uuid-1": {
        "user_name": "Nguyen Van A",
        "vote_type": "APPROVE",
        "voted_at": "2025-12-22T10:05:00Z"
      },
      "user-uuid-2": {
        "user_name": "Tran Van B",
        "vote_type": "APPROVE",
        "voted_at": "2025-12-22T10:10:00Z"
      },
      "user-uuid-3": {
        "user_name": "Le Van C",
        "vote_type": "REJECT",
        "comment": "Price too high",
        "voted_at": "2025-12-22T10:15:00Z"
      }
    },
    "vote_summary": {
      "total_members": 4,
      "approve": 2,
      "reject": 1,
      "pending": 1,
      "threshold": 0.6,
      "current_approval_rate": 0.66,
      "will_pass": true
    },
    "note": "Good entry point for VNM",
    "expires_at": "2025-12-23T10:00:00Z",
    "created_at": "2025-12-22T10:00:00Z"
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 5.18. POST /api/v1/groups/{group_id}/proposals/{proposal_id}/vote

**Bỏ phiếu**

**Request:**
```http
POST /api/v1/groups/group-uuid/proposals/proposal-uuid/vote
Authorization: Bearer {access_token}
X-User-ID: user-uuid
Content-Type: application/json

{
  "vote_type": "APPROVE",
  "comment": "Looks good!"
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "proposal_id": "proposal-uuid",
    "my_vote": "APPROVE",
    "vote_summary": {
      "approve": 3,
      "reject": 1,
      "pending": 0,
      "current_approval_rate": 0.75,
      "will_pass": true
    },
    "proposal_status": "APPROVED"
  },
  "message": "Vote recorded. Proposal approved!",
  "timestamp": "2025-12-22T10:20:00Z"
}
```

---

### 5.19. DELETE /api/v1/groups/{group_id}/proposals/{proposal_id}

**Hủy proposal (Creator/Owner only)**

**Request:**
```http
DELETE /api/v1/groups/group-uuid/proposals/proposal-uuid
Authorization: Bearer {access_token}
X-User-ID: creator-uuid
```

---

### 5.20. POST /api/v1/groups/{group_id}/proposals/{proposal_id}/execute

**Force execute approved proposal (Owner only, if not auto-executed)**

**Request:**
```http
POST /api/v1/groups/group-uuid/proposals/proposal-uuid/execute
Authorization: Bearer {access_token}
X-User-ID: owner-uuid
```

---

### 5.21. DELETE /api/v1/groups/{group_id}

**Dissolve group**

**Request:**
```http
DELETE /api/v1/groups/group-uuid
Authorization: Bearer {access_token}
X-User-ID: owner-uuid
Content-Type: application/json

{
  "reason": "No longer needed"
}
```

---

## 6. VOTING WORKFLOWS

### 6.1. UNANIMOUS Voting Flow

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Proposal   │────►│   Member    │────►│   Member    │───► ... ───►
│  Created    │     │   Votes     │     │   Votes     │
└─────────────┘     └─────────────┘     └─────────────┘
                           │                   │
                     ┌─────┴─────┐       ┌─────┴─────┐
                     │           │       │           │
                     ▼           ▼       ▼           ▼
                 APPROVE     REJECT   APPROVE     REJECT
                     │           │       │           │
                     │           ▼       │           │
                     │     ┌───────────┐ │           │
                     │     │ REJECTED  │◄┘           │
                     │     │ (Any 1)   │◄────────────┘
                     │     └───────────┘
                     │
                     ▼ (All Approve)
               ┌───────────┐
               │ APPROVED  │────────► Execute
               └───────────┘
```

### 6.2. MAJORITY Voting Flow

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Proposal   │────►│  Voting     │────►│ Deadline or │
│  Created    │     │  In Progress│     │ All Voted   │
└─────────────┘     └─────────────┘     └─────────────┘
                                               │
                                   ┌───────────┼───────────┐
                                   │           │           │
                                   ▼           ▼           ▼
                            Approve > 60%  Approve ≤ 60%  Timeout
                                   │           │           │
                                   ▼           ▼           ▼
                            ┌───────────┐ ┌───────────┐ ┌───────────┐
                            │ APPROVED  │ │ REJECTED  │ │ EXPIRED   │
                            └─────┬─────┘ └───────────┘ └───────────┘
                                  │
                                  ▼
                            Execute (only
                            approvers)
```

### 6.3. FOLLOW_LEADER Voting Flow

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Leader     │────►│ Veto Window │────►│  Window     │
│  Proposes   │     │  (30 secs)  │     │  Closes     │
└─────────────┘     └─────────────┘     └─────────────┘
                           │                   │
                           │                   │
                    Members can VETO           │
                           │                   │
                           ▼                   ▼
                    ┌───────────┐       ┌───────────┐
                    │ Member    │       │  AUTO     │────► Execute
                    │ Vetoed    │       │ APPROVED  │     (excluding
                    │ (Excluded)│       └───────────┘      vetoed)
                    └───────────┘
```

### 6.4. Execution Flow (Parallel Orders)

```
┌─────────────────────────────────────────────────────────────────┐
│                    Proposal APPROVED                             │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│              Calculate Final Allocations                         │
│   (Exclude: rejected/vetoed members)                            │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                  Parallel Order Submission                       │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐  ┌───────────┐    │
│  │ Member A  │  │ Member B  │  │ Member C  │  │ Member D  │    │
│  │ → TCBS   │  │ → SSI     │  │ → VNDirect│  │ → Mock    │    │
│  │ 2.5M     │  │ 2.5M      │  │ (vetoed)  │  │ 2.5M      │    │
│  └─────┬─────┘  └─────┬─────┘  └───────────┘  └─────┬─────┘    │
│        │              │                             │           │
│        │   < 500ms spread between all orders        │           │
│        │              │                             │           │
│        ▼              ▼                             ▼           │
│  ┌───────────┐  ┌───────────┐                ┌───────────┐     │
│  │ SUBMITTED │  │ SUBMITTED │                │ SUBMITTED │     │
│  └───────────┘  └───────────┘                └───────────┘     │
└─────────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                  Track Order Statuses                            │
│           Update Virtual Ledger on Fill                          │
│              Notify Members of Results                           │
└─────────────────────────────────────────────────────────────────┘
```

---

## 7. BUSINESS RULES

### 7.1. Group Creation Rules

| Rule ID | Description |
|---------|-------------|
| BR-GRP-001 | Chỉ ACTIVE users có thể tạo group |
| BR-GRP-002 | Group name: 2-100 characters |
| BR-GRP-003 | COUPLE groups chỉ có 2 members |
| BR-GRP-004 | FRIENDS max 20 members |
| BR-GRP-005 | FAMILY max 10 members |
| BR-GRP-006 | COMMUNITY max 1000 members |

### 7.2. Membership Rules

| Rule ID | Description |
|---------|-------------|
| BR-GRP-010 | Owner không thể rời group (chỉ dissolve) |
| BR-GRP-011 | Member phải link broker trước khi participate |
| BR-GRP-012 | Child members phải có daily limit set |
| BR-GRP-013 | Allocation total phải = 100% |
| BR-GRP-014 | Cannot remove member with pending proposals |

### 7.3. Voting Rules

| Rule ID | Description |
|---------|-------------|
| BR-GRP-020 | UNANIMOUS: 100% approve required |
| BR-GRP-021 | MAJORITY: > threshold approve (default 50%) |
| BR-GRP-022 | FOLLOW_LEADER: auto-approve after veto window |
| BR-GRP-023 | Proposal expires after timeout (default 24h) |
| BR-GRP-024 | Expired proposal = REJECTED |
| BR-GRP-025 | Cannot vote on expired/executed proposals |

### 7.4. Execution Rules

| Rule ID | Description |
|---------|-------------|
| BR-GRP-030 | All orders sent within 500ms |
| BR-GRP-031 | Rejected members excluded from execution |
| BR-GRP-032 | Failed orders do not affect others |
| BR-GRP-033 | Partial execution marked as PARTIAL |
| BR-GRP-034 | Virtual ledger updated on fill |

### 7.5. FAMILY Specific Rules

| Rule ID | Description |
|---------|-------------|
| BR-GRP-040 | Only PARENT can create proposals |
| BR-GRP-041 | Child orders go through parent's broker |
| BR-GRP-042 | Child daily limit enforced |
| BR-GRP-043 | Parent can override child veto |

---

## 8. ERROR HANDLING

### 8.1. Error Codes

| Code | HTTP | Description |
|------|------|-------------|
| ERR_GROUP_NOT_FOUND | 404 | Group không tồn tại |
| ERR_NOT_GROUP_MEMBER | 403 | User không phải member |
| ERR_NOT_GROUP_OWNER | 403 | User không phải owner |
| ERR_GROUP_FULL | 400 | Group đã đủ members |
| ERR_ALREADY_MEMBER | 400 | User đã là member |
| ERR_INVITATION_NOT_FOUND | 404 | Invitation không tồn tại |
| ERR_INVITATION_EXPIRED | 400 | Invitation đã expired |
| ERR_BROKER_NOT_LINKED | 400 | Member chưa link broker |
| ERR_PROPOSAL_NOT_FOUND | 404 | Proposal không tồn tại |
| ERR_PROPOSAL_EXPIRED | 400 | Proposal đã expired |
| ERR_ALREADY_VOTED | 400 | Đã vote cho proposal này |
| ERR_CANNOT_PROPOSE | 403 | Không có quyền tạo proposal |
| ERR_INSUFFICIENT_FUNDS | 400 | Members không đủ funds |
| ERR_BLACKLISTED_SYMBOL | 400 | Symbol bị blacklist |
| ERR_PENDING_PROPOSALS | 400 | Có pending proposals |
| ERR_CHILD_LIMIT_EXCEEDED | 400 | Vượt daily limit của child |

---

## 9. TEST CASES

### 9.1. Group Creation Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-GRP-001 | Create FRIENDS group | 201, Group created |
| TC-GRP-002 | Create COUPLE group | 201, Group created |
| TC-GRP-003 | Create with invalid name | 400, Validation error |

### 9.2. Membership Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-GRP-M001 | Invite member by email | 201, Invitation sent |
| TC-GRP-M002 | Accept invitation | 200, Joined group |
| TC-GRP-M003 | Leave group as member | 200, Left |
| TC-GRP-M004 | Leave group as owner | 400, Cannot leave |
| TC-GRP-M005 | Add 3rd to COUPLE | 400, Group full |

### 9.3. Voting Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-GRP-V001 | UNANIMOUS all approve | APPROVED |
| TC-GRP-V002 | UNANIMOUS one reject | REJECTED |
| TC-GRP-V003 | MAJORITY 60% approve | APPROVED |
| TC-GRP-V004 | MAJORITY 40% approve | REJECTED |
| TC-GRP-V005 | FOLLOW_LEADER no veto | APPROVED |
| TC-GRP-V006 | FOLLOW_LEADER with veto | APPROVED (excluding vetoed) |

### 9.4. Execution Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-GRP-E001 | Execute with all succeed | EXECUTED |
| TC-GRP-E002 | Execute with one fail | PARTIAL |
| TC-GRP-E003 | Execute within 500ms | Timing verified |
| TC-GRP-E004 | Ledger updated after fill | Ledger correct |

---

*Document Version: 1.0 | Last Updated: 2025-12-22 | Status: Draft*
