"""User DTOs - Request/Response models for User operations."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


# ============================================================================
# REQUEST DTOs
# ============================================================================


class CreateUserRequest(BaseModel):
    """Request to create a new user account."""

    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=100)
    password: str | None = Field(None, min_length=8, max_length=100)
    role: str = Field(default="adult")
    phone: str | None = None
    date_of_birth: datetime | None = None
    parent_id: UUID | None = None


class UpdateProfileRequest(BaseModel):
    """Request to update user profile."""

    full_name: str | None = Field(None, min_length=2, max_length=100)
    phone: str | None = None
    avatar_url: str | None = Field(None, max_length=500)
    bio: str | None = Field(None, max_length=500)
    date_of_birth: datetime | None = None


class UpdateSettingsRequest(BaseModel):
    """Request to update user settings."""

    push_enabled: bool | None = None
    email_notifications: bool | None = None
    sms_notifications: bool | None = None
    theme: str | None = Field(None, pattern="^(light|dark|system)$")
    language: str | None = Field(None, pattern="^(vi|en)$")
    default_order_type: str | None = Field(None, pattern="^(LIMIT|MARKET)$")
    confirm_before_order: bool | None = None
    show_portfolio_value: bool | None = None
    profile_visibility: str | None = Field(None, pattern="^(public|friends|private)$")
    show_real_name_in_groups: bool | None = None
    kids_mode_enabled: bool | None = None
    daily_login_reminder: bool | None = None


class UpdateInvestmentProfileRequest(BaseModel):
    """Request to update investment profile."""

    risk_tolerance: str | None = Field(None, pattern="^(conservative|moderate|aggressive)$")
    investment_experience: str | None = Field(
        None, pattern="^(beginner|intermediate|expert)$"
    )
    investment_goals: list[str] | None = None
    preferred_sectors: list[str] | None = None


class CreateChildRequest(BaseModel):
    """Request to create a child account."""

    full_name: str = Field(..., min_length=2, max_length=100)
    date_of_birth: datetime
    email: EmailStr | None = None


# ============================================================================
# RESPONSE DTOs
# ============================================================================


class UserSettingsResponse(BaseModel):
    """User settings in response."""

    model_config = {"from_attributes": True}

    push_enabled: bool = True
    email_notifications: bool = True
    sms_notifications: bool = False
    theme: str = "light"
    language: str = "vi"
    default_order_type: str = "LIMIT"
    confirm_before_order: bool = True
    show_portfolio_value: bool = True
    profile_visibility: str = "friends"
    show_real_name_in_groups: bool = True
    kids_mode_enabled: bool = False
    daily_login_reminder: bool = False


class InvestmentProfileResponse(BaseModel):
    """Investment profile in response."""

    model_config = {"from_attributes": True}

    risk_tolerance: str = "moderate"
    investment_experience: str = "beginner"
    investment_goals: list[str] = ["long_term_growth"]
    preferred_sectors: list[str] = []


class UserResponse(BaseModel):
    """User response DTO."""

    model_config = {"from_attributes": True}

    id: UUID
    email: str
    full_name: str
    role: str
    phone: str | None = None
    date_of_birth: datetime | None = None
    avatar_url: str | None = None
    bio: str | None = None
    parent_id: UUID | None = None
    status: str
    email_verified: bool
    phone_verified: bool
    last_login_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class UserDetailResponse(UserResponse):
    """Detailed user response with settings and investment profile."""

    settings: UserSettingsResponse = UserSettingsResponse()
    investment_profile: InvestmentProfileResponse = InvestmentProfileResponse()
