"""
API Routes for Users
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import List

from src.api.schemas import (
    CreateUserRequest,
    UpdateUserRequest,
    UserResponse,
    ApiResponse,
)
from src.api.dependencies import get_user_service
from src.services.user_service import UserService
from src.domain.user import UserRole

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("", response_model=ApiResponse)
async def create_user(
    request: CreateUserRequest, user_service: UserService = Depends(get_user_service)
):
    """Create a new user"""
    result = await user_service.create_user(
        email=request.email,
        full_name=request.full_name,
        role=UserRole(request.role.value),
        phone=request.phone,
        date_of_birth=request.date_of_birth,
        parent_id=request.parent_id,
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(
        data=result.value.to_dict(), message="User created successfully"
    )


@router.get("/{user_id}", response_model=ApiResponse)
async def get_user(user_id: str, user_service: UserService = Depends(get_user_service)):
    """Get user by ID"""
    result = await user_service.get_user(user_id)

    if result.is_failure:
        raise HTTPException(status_code=404, detail=result.error)

    return ApiResponse.ok(data=result.value.to_dict())


@router.get("/email/{email}", response_model=ApiResponse)
async def get_user_by_email(
    email: str, user_service: UserService = Depends(get_user_service)
):
    """Get user by email"""
    result = await user_service.get_user_by_email(email)

    if result.is_failure:
        raise HTTPException(status_code=404, detail=result.error)

    return ApiResponse.ok(data=result.value.to_dict())


@router.put("/{user_id}", response_model=ApiResponse)
async def update_user(
    user_id: str,
    request: UpdateUserRequest,
    user_service: UserService = Depends(get_user_service),
):
    """Update user profile"""
    result = await user_service.update_profile(
        user_id=user_id, full_name=request.full_name, phone=request.phone
    )

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(data=result.value.to_dict(), message="Profile updated")


@router.post("/{user_id}/activate", response_model=ApiResponse)
async def activate_user(
    user_id: str, user_service: UserService = Depends(get_user_service)
):
    """Activate user account"""
    result = await user_service.activate_user(user_id)

    if result.is_failure:
        raise HTTPException(status_code=400, detail=result.error)

    return ApiResponse.ok(data=result.value.to_dict(), message="User activated")


@router.get("/{user_id}/children", response_model=ApiResponse)
async def get_children(
    user_id: str, user_service: UserService = Depends(get_user_service)
):
    """Get children of a parent user"""
    children = await user_service.get_children(user_id)
    return ApiResponse.ok(data=[c.to_dict() for c in children])
