"""
Pydantic schemas for API request/response validation.
"""

from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


# ============================================================================
# ENUMS
# ============================================================================

class UserRoleSchema(str, Enum):
    ADULT = "ADULT"
    PARENT = "PARENT"
    CHILD = "CHILD"


class GroupTypeSchema(str, Enum):
    FRIENDS = "FRIENDS"
    COUPLE = "COUPLE"
    FAMILY = "FAMILY"
    COMMUNITY = "COMMUNITY"


class BrokerTypeSchema(str, Enum):
    TCBS = "TCBS"
    SSI = "SSI"
    VNDIRECT = "VNDIRECT"
    MOCK = "MOCK"


class OrderSideSchema(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderTypeSchema(str, Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    ATO = "ATO"
    ATC = "ATC"


class VotingMechanismSchema(str, Enum):
    UNANIMOUS = "UNANIMOUS"
    MAJORITY = "MAJORITY"
    FOLLOW_LEADER = "FOLLOW_LEADER"


class AllocationMethodSchema(str, Enum):
    EQUAL_AMOUNT = "EQUAL_AMOUNT"
    EQUAL_PERCENT = "EQUAL_PERCENT"
    CUSTOM = "CUSTOM"


class MemberRoleSchema(str, Enum):
    OWNER = "OWNER"
    LEADER = "LEADER"
    MEMBER = "MEMBER"
    FOLLOWER = "FOLLOWER"
    CHILD = "CHILD"


# ============================================================================
# USER SCHEMAS
# ============================================================================

class UserRoleSchema(str, Enum):
    ADULT = "ADULT"
    PARENT = "PARENT"
    CHILD = "CHILD"
    TEEN = "TEEN"


class RiskToleranceSchema(str, Enum):
    CONSERVATIVE = "CONSERVATIVE"
    MODERATE = "MODERATE"
    AGGRESSIVE = "AGGRESSIVE"


class CreateUserRequest(BaseModel):
    """Request to create a new user account"""
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=100)
    password: Optional[str] = Field(None, min_length=8, max_length=100)
    role: UserRoleSchema = UserRoleSchema.ADULT
    phone: Optional[str] = None
    date_of_birth: Optional[datetime] = None
    parent_id: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "full_name": "Nguyen Van A",
                "password": "securepassword123",
                "role": "ADULT",
                "phone": "0901234567"
            }
        }


class UpdateUserRequest(BaseModel):
    """Request to update user profile (UC-USR-002)"""
    full_name: Optional[str] = Field(None, min_length=2, max_length=100)
    phone: Optional[str] = None
    avatar_url: Optional[str] = Field(None, max_length=500)
    bio: Optional[str] = Field(None, max_length=500)
    date_of_birth: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "full_name": "Nguyen Van B",
                "phone": "0909876543",
                "bio": "Investor tại Việt Nam"
            }
        }


class UserSettingsRequest(BaseModel):
    """Request to update user settings (UC-USR-003)"""
    push_enabled: Optional[bool] = None
    email_notifications: Optional[bool] = None
    sms_notifications: Optional[bool] = None
    theme: Optional[str] = Field(None, pattern="^(light|dark|system)$")
    language: Optional[str] = Field(None, pattern="^(vi|en)$")
    default_order_type: Optional[str] = Field(None, pattern="^(LIMIT|MARKET)$")
    confirm_before_order: Optional[bool] = None
    show_portfolio_value: Optional[bool] = None
    profile_visibility: Optional[str] = Field(None, pattern="^(public|friends|private)$")
    show_real_name_in_groups: Optional[bool] = None
    kids_mode_enabled: Optional[bool] = None
    daily_login_reminder: Optional[bool] = None

    class Config:
        json_schema_extra = {
            "example": {
                "theme": "dark",
                "language": "vi",
                "push_enabled": True,
                "confirm_before_order": True
            }
        }


class InvestmentProfileRequest(BaseModel):
    """Request to update investment profile"""
    risk_tolerance: Optional[RiskToleranceSchema] = None
    investment_experience: Optional[str] = Field(None, pattern="^(beginner|intermediate|expert)$")
    investment_goals: Optional[List[str]] = None
    preferred_sectors: Optional[List[str]] = None

    class Config:
        json_schema_extra = {
            "example": {
                "risk_tolerance": "MODERATE",
                "investment_experience": "beginner",
                "investment_goals": ["long_term_growth", "dividend_income"],
                "preferred_sectors": ["technology", "banking"]
            }
        }


class CreateChildRequest(BaseModel):
    """Request to create a child account (UC-USR-005)"""
    full_name: str = Field(..., min_length=2, max_length=100)
    date_of_birth: datetime
    email: Optional[EmailStr] = None

    class Config:
        json_schema_extra = {
            "example": {
                "full_name": "Nguyen Van Con",
                "date_of_birth": "2015-05-15T00:00:00Z"
            }
        }


class UserSettingsResponse(BaseModel):
    """User settings in response"""
    push_enabled: bool
    email_notifications: bool
    sms_notifications: bool
    theme: str
    language: str
    default_order_type: str
    confirm_before_order: bool
    show_portfolio_value: bool
    profile_visibility: str
    show_real_name_in_groups: bool
    kids_mode_enabled: bool
    daily_login_reminder: bool


class InvestmentProfileResponse(BaseModel):
    """Investment profile in response"""
    risk_tolerance: str
    investment_experience: str
    investment_goals: List[str]
    preferred_sectors: List[str]


class UserResponse(BaseModel):
    """Full user response"""
    id: str
    email: str
    full_name: str
    role: str
    phone: Optional[str]
    date_of_birth: Optional[str]
    avatar_url: Optional[str]
    bio: Optional[str]
    parent_id: Optional[str]
    status: str
    broker_account_ids: List[str]
    group_ids: List[str]
    settings: UserSettingsResponse
    investment_profile: InvestmentProfileResponse
    email_verified: bool
    phone_verified: bool
    last_login_at: Optional[str]
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class UserSummaryResponse(BaseModel):
    """Simplified user response for lists"""
    id: str
    email: str
    full_name: str
    role: str
    avatar_url: Optional[str]
    status: str

    class Config:
        from_attributes = True


class ChildResponse(BaseModel):
    """Child account response"""
    id: str
    full_name: str
    role: str
    age: Optional[int]
    avatar_url: Optional[str]
    status: str
    created_at: str

    class Config:
        from_attributes = True


# ============================================================================
# BROKER SCHEMAS
# ============================================================================

class ConnectBrokerRequest(BaseModel):
    broker_type: BrokerTypeSchema
    broker_account_id: str
    credentials: Dict[str, Any] = Field(default_factory=dict)

    class Config:
        json_schema_extra = {
            "example": {
                "broker_type": "MOCK",
                "broker_account_id": "123456789",
                "credentials": {"username": "user", "password": "pass"}
            }
        }


class PlaceOrderRequest(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=10)
    side: OrderSideSchema
    quantity: int = Field(..., gt=0)
    order_type: OrderTypeSchema = OrderTypeSchema.LIMIT
    price: Optional[float] = Field(None, gt=0)

    class Config:
        json_schema_extra = {
            "example": {
                "symbol": "VNM",
                "side": "BUY",
                "quantity": 100,
                "order_type": "LIMIT",
                "price": 78000
            }
        }


class BrokerAccountResponse(BaseModel):
    id: str
    user_id: str
    broker_type: str
    broker_account_id: str
    account_name: str
    connection_status: str
    buying_power: float
    total_market_value: float
    last_sync_at: Optional[datetime]
    created_at: datetime


class PortfolioPositionResponse(BaseModel):
    symbol: str
    quantity: int
    avg_cost: float
    current_price: float
    market_value: float
    unrealized_pnl: float
    unrealized_pnl_percent: float


class StockQuoteResponse(BaseModel):
    symbol: str
    price: float
    open: float
    high: float
    low: float
    volume: int
    change: float
    change_percent: float
    timestamp: datetime


class OrderResultResponse(BaseModel):
    order_id: str
    status: str
    filled_quantity: int
    filled_price: Optional[float]
    message: Optional[str]
    executed_at: Optional[datetime]


# ============================================================================
# GROUP SCHEMAS
# ============================================================================

class GroupSettingsSchema(BaseModel):
    voting_mechanism: VotingMechanismSchema = VotingMechanismSchema.MAJORITY
    allocation_method: AllocationMethodSchema = AllocationMethodSchema.EQUAL_PERCENT
    majority_threshold: float = Field(0.5, ge=0.5, le=1.0)
    veto_window_seconds: int = Field(30, ge=0, le=300)
    require_broker_link: bool = True
    blacklist_symbols: List[str] = Field(default_factory=list)
    max_position_percent: float = Field(0.2, ge=0.05, le=0.5)


class CreateGroupRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    group_type: GroupTypeSchema
    description: Optional[str] = Field(None, max_length=500)
    settings: Optional[GroupSettingsSchema] = None

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Investment Squad",
                "group_type": "FRIENDS",
                "description": "Our friend group for investing together"
            }
        }


class AddMemberRequest(BaseModel):
    user_id: str
    role: MemberRoleSchema = MemberRoleSchema.MEMBER


class LinkBrokerRequest(BaseModel):
    broker_account_id: str


class SetDailyLimitRequest(BaseModel):
    daily_limit: float = Field(..., gt=0)


class GroupMemberResponse(BaseModel):
    user_id: str
    role: str
    broker_account_id: Optional[str]
    allocation_percent: float
    daily_limit: Optional[float]
    joined_at: datetime
    is_active: bool


class GroupResponse(BaseModel):
    id: str
    name: str
    group_type: str
    owner_id: str
    description: Optional[str]
    settings: Dict[str, Any]
    members: List[GroupMemberResponse]
    member_count: int
    is_active: bool
    ledger_id: Optional[str]
    created_at: datetime
    updated_at: datetime


# ============================================================================
# LEDGER SCHEMAS
# ============================================================================

class VirtualPositionResponse(BaseModel):
    user_id: str
    symbol: str
    quantity: int
    avg_cost: float
    total_cost: float
    allocated_at: datetime


class LedgerAllocationRequest(BaseModel):
    user_id: str
    quantity: int = Field(..., gt=0)
    price: float = Field(..., gt=0)


class RecordAllocationRequest(BaseModel):
    symbol: str
    allocations: List[LedgerAllocationRequest]
    order_id: Optional[str] = None


class TransferOwnershipRequest(BaseModel):
    from_user_id: str
    to_user_id: str
    symbol: str
    quantity: int = Field(..., gt=0)
    note: Optional[str] = None


class RecordGiftRequest(BaseModel):
    to_user_id: str
    symbol: str
    quantity: int = Field(..., gt=0)
    price: float = Field(..., gt=0)
    from_user_id: Optional[str] = None
    note: Optional[str] = None


class AddBalanceRequest(BaseModel):
    user_id: str
    amount: float = Field(..., gt=0)
    note: Optional[str] = None


class LedgerSummaryResponse(BaseModel):
    id: str
    group_id: str
    owner_broker_account_id: str
    positions: List[Dict[str, Any]]
    virtual_balances: Dict[str, float]
    entry_count: int
    created_at: datetime
    updated_at: datetime


class UserNAVResponse(BaseModel):
    user_id: str
    group_id: str
    cash_balance: float
    positions: List[Dict[str, Any]]
    total_market_value: float
    total_cost: float
    total_unrealized_pnl: float
    total_unrealized_pnl_percent: float
    total_nav: float


# ============================================================================
# COMMON SCHEMAS
# ============================================================================

class ApiResponse(BaseModel):
    success: bool
    message: Optional[str] = None
    data: Optional[Any] = None

    @classmethod
    def ok(cls, data: Any = None, message: str = "Success") -> "ApiResponse":
        return cls(success=True, message=message, data=data)

    @classmethod
    def error(cls, message: str, data: Any = None) -> "ApiResponse":
        return cls(success=False, message=message, data=data)


class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: datetime
