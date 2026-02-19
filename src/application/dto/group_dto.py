"""Group DTOs - Request/Response models for Group operations."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


# ============================================================================
# REQUEST DTOs
# ============================================================================


class GroupSettingsRequest(BaseModel):
    """Group settings for creation/update."""

    voting_mechanism: str = Field(default="majority")
    allocation_method: str = Field(default="equal_percent")
    majority_threshold: float = Field(0.5, ge=0.5, le=1.0)
    veto_window_seconds: int = Field(30, ge=0, le=300)
    require_broker_link: bool = True
    blacklist_symbols: list[str] = Field(default_factory=list)
    max_position_percent: float = Field(0.2, ge=0.05, le=0.5)


class CreateGroupRequest(BaseModel):
    """Request to create a new group."""

    name: str = Field(..., min_length=2, max_length=100)
    group_type: str
    owner_id: UUID
    description: str | None = Field(None, max_length=500)
    settings: GroupSettingsRequest | None = None


class AddMemberRequest(BaseModel):
    """Request to add a member to a group."""

    user_id: UUID
    role: str = Field(default="member")
    allocation_percent: float = Field(default=0.0, ge=0.0, le=1.0)


class UpdateGroupSettingsRequest(BaseModel):
    """Request to update group settings."""

    voting_mechanism: str | None = None
    allocation_method: str | None = None
    majority_threshold: float | None = Field(None, ge=0.5, le=1.0)
    veto_window_seconds: int | None = Field(None, ge=0, le=300)
    require_broker_link: bool | None = None
    blacklist_symbols: list[str] | None = None
    max_position_percent: float | None = Field(None, ge=0.05, le=0.5)


class SetDailyLimitRequest(BaseModel):
    """Request to set daily limit for a child member."""

    daily_limit: float = Field(..., gt=0)


class LinkBrokerRequest(BaseModel):
    """Request to link a broker account to a group member."""

    broker_account_id: UUID


# ============================================================================
# RESPONSE DTOs
# ============================================================================


class GroupMemberResponse(BaseModel):
    """Group member response DTO."""

    model_config = {"from_attributes": True}

    id: UUID
    group_id: UUID
    user_id: UUID
    role: str
    broker_account_id: UUID | None = None
    allocation_percent: float
    daily_limit: float | None = None
    joined_at: datetime
    is_active: bool


class GroupResponse(BaseModel):
    """Group response DTO."""

    model_config = {"from_attributes": True}

    id: UUID
    name: str
    group_type: str
    owner_id: UUID
    description: str | None = None
    is_active: bool
    settings: dict[str, Any] | None = None
    created_at: datetime
    updated_at: datetime


class GroupDetailResponse(GroupResponse):
    """Detailed group response with members."""

    members: list[GroupMemberResponse] = []
    member_count: int = 0
