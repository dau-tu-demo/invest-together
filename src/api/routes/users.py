"""
API Routes for Users Module
Based on 02-USER-MODULE.md requirements

Endpoints:
- GET  /api/v1/users/me          - Get current user profile (UC-USR-001)
- PUT  /api/v1/users/me          - Update profile (UC-USR-002)
- PUT  /api/v1/users/me/settings - Update settings (UC-USR-003)
- PUT  /api/v1/users/me/investment-profile - Update investment profile
- GET  /api/v1/users/me/children - Get children list (UC-USR-004)
- POST /api/v1/users/me/children - Create child account (UC-USR-005)
- GET  /api/v1/users/{id}        - Get user by ID
- POST /api/v1/users             - Create user (for registration)
"""

from fastapi import APIRouter, HTTPException, Depends, Header, Query
from typing import List, Optional

from src.api.schemas import (
    CreateUserRequest,
    UpdateUserRequest,
    UserSettingsRequest,
    InvestmentProfileRequest,
    CreateChildRequest,
    UserResponse,
    UserSummaryResponse,
    ChildResponse,
    ApiResponse,
)
from src.api.dependencies import get_user_service
from src.services.user_service import UserService
from src.domain.user import UserRole

router = APIRouter(prefix="/users", tags=["Users"])


# =============================================================================
# Helper function to get current user (simplified - in production use JWT)
# =============================================================================
async def get_current_user_id(
    x_user_id: Optional[str] = Header(None, alias="X-User-ID")
) -> str:
    """
    Get current user ID from header.
    In production, this would decode JWT token.
    For demo, we use X-User-ID header.
    """
    if not x_user_id:
        raise HTTPException(
            status_code=401,
            detail="Missing X-User-ID header. Please provide user ID."
        )
    return x_user_id


# =============================================================================
# UC-USR-001: Get Current User Profile
# =============================================================================
@router.get("/me", response_model=ApiResponse)
async def get_current_user(
    user_id: str = Depends(get_current_user_id),
    user_service: UserService = Depends(get_user_service),
):
    """
    Get current authenticated user's profile.
    Returns full profile including settings and investment_profile.
    """
    result = await user_service.get_current_user(user_id)

    if result.is_failure:
        raise HTTPException(status_code=404, detail=result.error)

    return ApiResponse.ok(data=result.value.to_dict())


# =============================================================================
# UC-USR-002: Update Profile
# =============================================================================
@router.put("/me", response_model=ApiResponse)
async def update_profile(
    request: UpdateUserRequest,
    user_id: str = Depends(get_current_user_id),
    user_service: UserService = Depends(get_user_service),
):
    """
    Update current user's profile.
    Partial update - only provided fields are updated.
    """
    result = await user_service.update_profile(
        user_id=user_id,
        full_name=request.full_name,
        phone=request.phone,
        avatar_url=request.avatar_url,
        bio=request.bio,
        date_of_birth=request.date_of_birth,
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(
        data=result.value.to_dict(),
        message="Profile updated successfully"
    )


# =============================================================================
# UC-USR-003: Update Settings
# =============================================================================
@router.put("/me/settings", response_model=ApiResponse)
async def update_settings(
    request: UserSettingsRequest,
    user_id: str = Depends(get_current_user_id),
    user_service: UserService = Depends(get_user_service),
):
    """
    Update current user's settings.
    Partial update - only provided fields are updated.
    """
    # Convert request to dict, excluding None values
    settings_data = request.model_dump(exclude_none=True)
    
    result = await user_service.update_settings(
        user_id=user_id,
        settings_data=settings_data,
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(
        data=result.value.settings.to_dict(),
        message="Settings updated successfully"
    )


# =============================================================================
# Update Investment Profile
# =============================================================================
@router.put("/me/investment-profile", response_model=ApiResponse)
async def update_investment_profile(
    request: InvestmentProfileRequest,
    user_id: str = Depends(get_current_user_id),
    user_service: UserService = Depends(get_user_service),
):
    """
    Update current user's investment profile.
    """
    result = await user_service.update_investment_profile(
        user_id=user_id,
        risk_tolerance=request.risk_tolerance.value if request.risk_tolerance else None,
        investment_experience=request.investment_experience,
        investment_goals=request.investment_goals,
        preferred_sectors=request.preferred_sectors,
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(
        data=result.value.investment_profile.to_dict(),
        message="Investment profile updated successfully"
    )


# =============================================================================
# UC-USR-004: Get Children
# =============================================================================
@router.get("/me/children", response_model=ApiResponse)
async def get_children(
    user_id: str = Depends(get_current_user_id),
    user_service: UserService = Depends(get_user_service),
):
    """
    Get list of children for current user (parent).
    Only available for PARENT or ADULT roles.
    """
    result = await user_service.get_children(user_id)

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    children_data = [
        {
            "id": child.id,
            "full_name": child.full_name,
            "role": child.role.value,
            "age": child.age,
            "avatar_url": child.avatar_url,
            "status": child.status.value,
            "created_at": child.created_at.isoformat(),
        }
        for child in result.value
    ]

    return ApiResponse.ok(data=children_data)


# =============================================================================
# UC-USR-005: Create Child Account
# =============================================================================
@router.post("/me/children", response_model=ApiResponse, status_code=201)
async def create_child(
    request: CreateChildRequest,
    user_id: str = Depends(get_current_user_id),
    user_service: UserService = Depends(get_user_service),
):
    """
    Create a child account under current user.
    Parent must be ADULT or PARENT role.
    Child age must be 7-17 years old.
    """
    result = await user_service.create_child_account(
        parent_id=user_id,
        full_name=request.full_name,
        date_of_birth=request.date_of_birth,
        email=request.email,
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(
        data=result.value.to_dict(),
        message="Child account created successfully"
    )


# =============================================================================
# Get User by ID (Admin or Self)
# =============================================================================
@router.get("/{user_id}", response_model=ApiResponse)
async def get_user(
    user_id: str,
    user_service: UserService = Depends(get_user_service),
):
    """Get user by ID"""
    result = await user_service.get_user(user_id)

    if result.is_failure:
        raise HTTPException(status_code=404, detail=result.error)

    return ApiResponse.ok(data=result.value.to_dict())


# =============================================================================
# Create User (Registration)
# =============================================================================
@router.post("", response_model=ApiResponse, status_code=201)
async def create_user(
    request: CreateUserRequest,
    user_service: UserService = Depends(get_user_service),
):
    """
    Create a new user account.
    For registration flow - in production, password would be hashed.
    """
    # Simple password hashing (in production use bcrypt)
    password_hash = None
    if request.password:
        import hashlib
        password_hash = hashlib.sha256(request.password.encode()).hexdigest()
    
    result = await user_service.create_user(
        email=request.email,
        full_name=request.full_name,
        password_hash=password_hash,
        role=UserRole(request.role.value),
        phone=request.phone,
        date_of_birth=request.date_of_birth,
        parent_id=request.parent_id,
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(
        data=result.value.to_dict(),
        message="User created successfully"
    )


# =============================================================================
# Activate User Account
# =============================================================================
@router.post("/{user_id}/activate", response_model=ApiResponse)
async def activate_user(
    user_id: str,
    user_service: UserService = Depends(get_user_service),
):
    """Activate user account (email verification callback)"""
    result = await user_service.activate_user(user_id)

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(
        data=result.value.to_dict(),
        message="User activated successfully"
    )


# =============================================================================
# Delete User Account
# =============================================================================
@router.delete("/{user_id}", response_model=ApiResponse)
async def delete_user(
    user_id: str,
    current_user_id: str = Depends(get_current_user_id),
    user_service: UserService = Depends(get_user_service),
):
    """
    Delete user account.
    User can only delete their own account.
    """
    if user_id != current_user_id:
        raise HTTPException(
            status_code=403,
            detail="Cannot delete other user's account"
        )
    
    result = await user_service.delete_user(user_id)

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(message="User deleted successfully")


# =============================================================================
# List Users (Admin only - simplified for demo)
# =============================================================================
@router.get("", response_model=ApiResponse)
async def list_users(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user_service: UserService = Depends(get_user_service),
):
    """List users with pagination (Admin function)"""
    result = await user_service.list_users(limit=limit, offset=offset)

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    users_data = [
        {
            "id": u.id,
            "email": str(u.email),
            "full_name": u.full_name,
            "role": u.role.value,
            "avatar_url": u.avatar_url,
            "status": u.status.value,
        }
        for u in result.value
    ]

    return ApiResponse.ok(data=users_data)
    """Get children of a parent user"""
    children = await user_service.get_children(user_id)
    return ApiResponse.ok(data=[c.to_dict() for c in children])
