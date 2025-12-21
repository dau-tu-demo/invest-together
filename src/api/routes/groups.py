"""
API Routes for Groups
"""

from fastapi import APIRouter, HTTPException, Depends, Header
from typing import List, Optional

from src.api.schemas import (
    CreateGroupRequest,
    AddMemberRequest,
    LinkBrokerRequest,
    SetDailyLimitRequest,
    GroupSettingsSchema,
    GroupResponse,
    ApiResponse,
)
from src.api.dependencies import get_group_service
from src.services.group_service import GroupService
from src.domain.group import (
    GroupType,
    GroupSettings,
    MemberRole,
    VotingMechanism,
    AllocationMethod,
)

router = APIRouter(prefix="/groups", tags=["Groups"])


def _convert_settings(schema: GroupSettingsSchema) -> GroupSettings:
    """Convert API schema to domain settings"""
    return GroupSettings(
        voting_mechanism=VotingMechanism(schema.voting_mechanism.value),
        allocation_method=AllocationMethod(schema.allocation_method.value),
        majority_threshold=schema.majority_threshold,
        veto_window_seconds=schema.veto_window_seconds,
        require_broker_link=schema.require_broker_link,
        blacklist_symbols=schema.blacklist_symbols,
        max_position_percent=schema.max_position_percent,
    )


@router.post("", response_model=ApiResponse)
async def create_group(
    request: CreateGroupRequest,
    x_user_id: str = Header(..., description="Current user ID"),
    group_service: GroupService = Depends(get_group_service),
):
    """Create a new investment group"""
    settings = _convert_settings(request.settings) if request.settings else None

    result = await group_service.create_group(
        name=request.name,
        group_type=GroupType(request.group_type.value),
        owner_id=x_user_id,
        description=request.description,
        settings=settings,
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(
        data=result.value.to_dict(), message="Group created successfully"
    )


@router.get("/{group_id}", response_model=ApiResponse)
async def get_group(
    group_id: str, group_service: GroupService = Depends(get_group_service)
):
    """Get group by ID"""
    result = await group_service.get_group(group_id)

    if result.is_failure:
        raise HTTPException(status_code=404, detail=result.error)

    return ApiResponse.ok(data=result.value.to_dict())


@router.get("/user/{user_id}", response_model=ApiResponse)
async def get_user_groups(
    user_id: str, group_service: GroupService = Depends(get_group_service)
):
    """Get all groups for a user"""
    groups = await group_service.get_user_groups(user_id)
    return ApiResponse.ok(data=[g.to_dict() for g in groups])


@router.post("/{group_id}/members", response_model=ApiResponse)
async def add_member(
    group_id: str,
    request: AddMemberRequest,
    x_user_id: str = Header(..., description="Current user ID"),
    group_service: GroupService = Depends(get_group_service),
):
    """Add a member to a group"""
    result = await group_service.add_member(
        group_id=group_id,
        user_id=request.user_id,
        role=MemberRole(request.role.value),
        added_by=x_user_id,
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(data=result.value.to_dict(), message="Member added")


@router.delete("/{group_id}/members/{user_id}", response_model=ApiResponse)
async def remove_member(
    group_id: str,
    user_id: str,
    x_user_id: str = Header(..., description="Current user ID"),
    group_service: GroupService = Depends(get_group_service),
):
    """Remove a member from a group"""
    result = await group_service.remove_member(
        group_id=group_id, user_id=user_id, removed_by=x_user_id
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(message="Member removed")


@router.get("/{group_id}/members", response_model=ApiResponse)
async def get_members(
    group_id: str, group_service: GroupService = Depends(get_group_service)
):
    """Get all members with details"""
    result = await group_service.get_group_members_with_details(group_id)

    if result.is_failure:
        raise HTTPException(status_code=404, detail=result.error)

    return ApiResponse.ok(data=result.value)


@router.post("/{group_id}/members/{user_id}/link-broker", response_model=ApiResponse)
async def link_broker_account(
    group_id: str,
    user_id: str,
    request: LinkBrokerRequest,
    group_service: GroupService = Depends(get_group_service),
):
    """Link a broker account to a group member"""
    result = await group_service.link_broker_account(
        group_id=group_id, user_id=user_id, broker_account_id=request.broker_account_id
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(message="Broker account linked")


@router.put("/{group_id}/settings", response_model=ApiResponse)
async def update_settings(
    group_id: str,
    request: GroupSettingsSchema,
    x_user_id: str = Header(..., description="Current user ID"),
    group_service: GroupService = Depends(get_group_service),
):
    """Update group settings"""
    settings = _convert_settings(request)

    result = await group_service.update_settings(
        group_id=group_id, settings=settings, updated_by=x_user_id
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(data=result.value.to_dict(), message="Settings updated")


@router.post("/{group_id}/children/{child_id}/daily-limit", response_model=ApiResponse)
async def set_child_daily_limit(
    group_id: str,
    child_id: str,
    request: SetDailyLimitRequest,
    x_user_id: str = Header(..., description="Current user ID"),
    group_service: GroupService = Depends(get_group_service),
):
    """Set daily limit for a child member"""
    result = await group_service.set_child_daily_limit(
        group_id=group_id,
        child_user_id=child_id,
        daily_limit=request.daily_limit,
        set_by=x_user_id,
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(message="Daily limit set")


# ============================================================================
# FAMILY-SPECIFIC ENDPOINTS
# ============================================================================


@router.post("/family", response_model=ApiResponse)
async def create_family_group(
    request: CreateGroupRequest,
    x_user_id: str = Header(..., description="Current user ID (parent)"),
    group_service: GroupService = Depends(get_group_service),
):
    """Create a family investment group"""
    result = await group_service.create_family_group(
        name=request.name, parent_id=x_user_id, description=request.description
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(data=result.value.to_dict(), message="Family group created")


@router.post("/family/{group_id}/children/{child_id}", response_model=ApiResponse)
async def add_child_to_family(
    group_id: str,
    child_id: str,
    request: SetDailyLimitRequest,
    group_service: GroupService = Depends(get_group_service),
):
    """Add a child to a family group"""
    result = await group_service.add_child_to_family(
        group_id=group_id, child_id=child_id, daily_limit=request.daily_limit
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(data=result.value.to_dict(), message="Child added to family")
