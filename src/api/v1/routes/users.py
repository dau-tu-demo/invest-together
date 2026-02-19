"""User API routes.

Endpoints:
- POST /users                    - Create user
- GET  /users/me                 - Get current user profile
- PUT  /users/me                 - Update profile
- PUT  /users/me/settings        - Update settings
- PUT  /users/me/investment-profile - Update investment profile
- GET  /users/me/children        - Get children list
- POST /users/me/children        - Create child account
- GET  /users/{user_id}          - Get user by ID
- POST /users/{user_id}/activate - Activate user
- POST /users/{user_id}/suspend  - Suspend user
- DELETE /users/{user_id}        - Delete user
"""

from uuid import UUID

from fastapi import APIRouter, Query

from src.api.dependencies import CurrentUserId, UserSvc
from src.application.dto.user_dto import (
    CreateChildRequest,
    CreateUserRequest,
    UpdateInvestmentProfileRequest,
    UpdateProfileRequest,
    UpdateSettingsRequest,
    UserDetailResponse,
    UserResponse,
)

router = APIRouter(prefix="/users", tags=["Users"])


# =============================================================================
# CREATE
# =============================================================================


@router.post("", response_model=UserResponse, status_code=201)
async def create_user(request: CreateUserRequest, svc: UserSvc):
    """Create a new user account."""
    return await svc.create_user(request)


# =============================================================================
# CURRENT USER (me)
# =============================================================================


@router.get("/me", response_model=UserDetailResponse)
async def get_current_user(user_id: CurrentUserId, svc: UserSvc):
    """Get current authenticated user's profile."""
    return await svc.get_user(user_id)


@router.put("/me", response_model=UserResponse)
async def update_profile(
    request: UpdateProfileRequest,
    user_id: CurrentUserId,
    svc: UserSvc,
):
    """Update current user's profile (partial update)."""
    return await svc.update_profile(user_id, request)


@router.put("/me/settings", response_model=UserResponse)
async def update_settings(
    request: UpdateSettingsRequest,
    user_id: CurrentUserId,
    svc: UserSvc,
):
    """Update current user's settings."""
    return await svc.update_settings(user_id, request)


@router.put("/me/investment-profile", response_model=UserResponse)
async def update_investment_profile(
    request: UpdateInvestmentProfileRequest,
    user_id: CurrentUserId,
    svc: UserSvc,
):
    """Update current user's investment profile."""
    return await svc.update_investment_profile(user_id, request)


@router.get("/me/children", response_model=list[UserResponse])
async def get_children(user_id: CurrentUserId, svc: UserSvc):
    """Get children for current user (parent)."""
    return await svc.get_children(user_id)


@router.post("/me/children", response_model=UserResponse, status_code=201)
async def create_child(
    request: CreateChildRequest,
    user_id: CurrentUserId,
    svc: UserSvc,
):
    """Create a child account under current user."""
    return await svc.create_child_account(user_id, request)


# =============================================================================
# BY ID
# =============================================================================


@router.get("/{user_id}", response_model=UserDetailResponse)
async def get_user(user_id: UUID, svc: UserSvc):
    """Get user by ID."""
    return await svc.get_user(user_id)


@router.post("/{user_id}/activate", response_model=UserResponse)
async def activate_user(user_id: UUID, svc: UserSvc):
    """Activate a user account."""
    return await svc.activate_user(user_id)


@router.post("/{user_id}/suspend", response_model=UserResponse)
async def suspend_user(user_id: UUID, svc: UserSvc):
    """Suspend a user account."""
    return await svc.suspend_user(user_id)


@router.delete("/{user_id}", status_code=204)
async def delete_user(user_id: UUID, svc: UserSvc):
    """Delete a user account."""
    await svc.delete_user(user_id)


# =============================================================================
# LIST
# =============================================================================


@router.get("", response_model=list[UserResponse])
async def list_users(
    svc: UserSvc,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """List users with pagination."""
    return await svc.list_users(limit=limit, offset=offset)
