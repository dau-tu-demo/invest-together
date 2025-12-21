"""
User Service.
Handles user management operations.
"""

from typing import Optional, List
from datetime import datetime

from src.core.base import Result
from src.domain.user import User, Email, PhoneNumber, UserRole, AccountStatus
from src.infrastructure.repositories import InMemoryUserRepository


class UserService:
    """
    Service for user management.
    Follows Single Responsibility Principle.
    """

    def __init__(self, user_repository: InMemoryUserRepository):
        self._user_repo = user_repository

    async def create_user(
        self,
        email: str,
        full_name: str,
        role: UserRole = UserRole.ADULT,
        phone: Optional[str] = None,
        date_of_birth: Optional[datetime] = None,
        parent_id: Optional[str] = None,
    ) -> Result[User]:
        """Create a new user"""
        try:
            email_vo = Email(email)
        except ValueError as e:
            return Result.fail(str(e))

        # Check if email already exists
        existing = await self._user_repo.get_by_email(email)
        if existing:
            return Result.fail("Email already registered")

        # Validate child account requirements
        if role == UserRole.CHILD:
            if not parent_id:
                return Result.fail("Child account requires parent_id")
            parent = await self._user_repo.get_by_id(parent_id)
            if not parent:
                return Result.fail("Parent account not found")
            if parent.role not in [UserRole.PARENT, UserRole.ADULT]:
                return Result.fail("Parent must be an adult account")

        phone_vo = PhoneNumber(phone) if phone else None

        user = User(
            email=email_vo,
            full_name=full_name,
            role=role,
            phone=phone_vo,
            date_of_birth=date_of_birth,
            parent_id=parent_id,
        )

        await self._user_repo.save(user)
        return Result.ok(user)

    async def get_user(self, user_id: str) -> Result[User]:
        """Get user by ID"""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            return Result.fail("User not found")
        return Result.ok(user)

    async def get_user_by_email(self, email: str) -> Result[User]:
        """Get user by email"""
        user = await self._user_repo.get_by_email(email)
        if not user:
            return Result.fail("User not found")
        return Result.ok(user)

    async def activate_user(self, user_id: str) -> Result[User]:
        """Activate a user account"""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            return Result.fail("User not found")

        user.activate()
        await self._user_repo.save(user)
        return Result.ok(user)

    async def update_profile(
        self, user_id: str, full_name: Optional[str] = None, phone: Optional[str] = None
    ) -> Result[User]:
        """Update user profile"""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            return Result.fail("User not found")

        phone_vo = PhoneNumber(phone) if phone else None
        user.update_profile(full_name=full_name, phone=phone_vo)

        await self._user_repo.save(user)
        return Result.ok(user)

    async def get_children(self, parent_id: str) -> List[User]:
        """Get all children of a parent"""
        all_users = await self._user_repo.get_all()
        return [u for u in all_users if u.parent_id == parent_id]

    async def promote_to_parent(self, user_id: str) -> Result[User]:
        """Promote an adult user to parent role"""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            return Result.fail("User not found")

        if user.role == UserRole.CHILD:
            return Result.fail("Cannot promote child to parent")

        # Update role internally
        user._role = UserRole.PARENT
        user.touch()

        await self._user_repo.save(user)
        return Result.ok(user)
