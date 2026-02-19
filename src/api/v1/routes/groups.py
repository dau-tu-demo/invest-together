"""Group API routes.

Endpoints:
- POST /groups                  - Create group
- GET  /groups/{group_id}       - Get group details
- GET  /groups/user/{user_id}   - Get user's groups
- GET  /groups/{group_id}/members - Get group members
- POST /groups/{group_id}/members - Add member
- DELETE /groups/{group_id}/members/{user_id} - Remove member
- PUT  /groups/{group_id}/settings - Update group settings
- PUT  /groups/{group_id}/members/{user_id}/broker - Link broker account
- PUT  /groups/{group_id}/members/{child_id}/daily-limit - Set daily limit
"""

from uuid import UUID

from fastapi import APIRouter

from src.api.dependencies import GroupSvc
from src.application.dto.group_dto import (
    AddMemberRequest,
    CreateGroupRequest,
    GroupDetailResponse,
    GroupMemberResponse,
    GroupResponse,
    LinkBrokerRequest,
    SetDailyLimitRequest,
    UpdateGroupSettingsRequest,
)

router = APIRouter(prefix="/groups", tags=["Groups"])


@router.post("", response_model=GroupResponse, status_code=201)
async def create_group(request: CreateGroupRequest, svc: GroupSvc):
    """Create a new investment group."""
    return await svc.create_group(request)


@router.get("/{group_id}", response_model=GroupDetailResponse)
async def get_group(group_id: UUID, svc: GroupSvc):
    """Get group by ID with members."""
    return await svc.get_group(group_id)


@router.get("/user/{user_id}", response_model=list[GroupResponse])
async def get_user_groups(user_id: UUID, svc: GroupSvc):
    """Get all groups a user belongs to."""
    return await svc.get_user_groups(user_id)


# =============================================================================
# MEMBERS
# =============================================================================


@router.get("/{group_id}/members", response_model=list[GroupMemberResponse])
async def get_group_members(group_id: UUID, svc: GroupSvc):
    """Get all active members of a group."""
    return await svc.get_group_members(group_id)


@router.post("/{group_id}/members", response_model=GroupMemberResponse, status_code=201)
async def add_member(group_id: UUID, request: AddMemberRequest, svc: GroupSvc):
    """Add a member to a group."""
    return await svc.add_member(group_id, request)


@router.delete("/{group_id}/members/{user_id}", status_code=204)
async def remove_member(group_id: UUID, user_id: UUID, svc: GroupSvc):
    """Remove a member from a group."""
    await svc.remove_member(group_id, user_id)


# =============================================================================
# SETTINGS & CONFIGURATION
# =============================================================================


@router.put("/{group_id}/settings", response_model=GroupResponse)
async def update_settings(
    group_id: UUID,
    request: UpdateGroupSettingsRequest,
    svc: GroupSvc,
):
    """Update group settings."""
    return await svc.update_settings(group_id, request)


@router.put(
    "/{group_id}/members/{user_id}/broker",
    response_model=GroupMemberResponse,
)
async def link_broker(
    group_id: UUID,
    user_id: UUID,
    request: LinkBrokerRequest,
    svc: GroupSvc,
):
    """Link a broker account to a group member."""
    return await svc.link_broker_account(group_id, user_id, request.broker_account_id)


@router.put(
    "/{group_id}/members/{child_id}/daily-limit",
    response_model=GroupMemberResponse,
)
async def set_daily_limit(
    group_id: UUID,
    child_id: UUID,
    request: SetDailyLimitRequest,
    svc: GroupSvc,
):
    """Set daily spending limit for a child member."""
    return await svc.set_child_daily_limit(group_id, child_id, request)
