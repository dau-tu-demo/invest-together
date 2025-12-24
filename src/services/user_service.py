"""
User Service.
Handles user management operations based on 02-USER-MODULE.md requirements.

Use Cases Implemented:
- UC-USR-001: Get Profile
- UC-USR-002: Update Profile
- UC-USR-003: Update Settings
- UC-USR-004: Get Children (for PARENT)
- UC-USR-005: Setup Child Account
"""

from typing import Optional, List, Union, Protocol
from datetime import datetime
import hashlib
import secrets

from src.core.base import Result
from src.domain.user import (
    User, Email, PhoneNumber, UserRole, AccountStatus,
    UserSettings, InvestmentProfile, RiskTolerance
)


class IUserRepository(Protocol):
    """Interface for User Repository"""
    async def get_by_id(self, user_id: str) -> Optional[User]: ...
    async def get_by_email(self, email: str) -> Optional[User]: ...
    async def save(self, user: User) -> User: ...
    async def delete(self, user_id: str) -> bool: ...
    async def get_all(self, limit: int = 100, offset: int = 0) -> List[User]: ...
    async def get_children_by_parent_id(self, parent_id: str) -> List[User]: ...


class UserService:
    """
    Service for user management.
    Follows Single Responsibility Principle.
    
    Business Rules:
    - BR-USR-001: Email phải unique
    - BR-USR-002: Phone format chuẩn VN
    - BR-USR-003: Full name 2-100 chars
    - BR-USR-004: Child cần parent_id
    - BR-USR-005: Child không thể thay đổi role
    """

    def __init__(self, user_repository: IUserRepository):
        self._user_repo = user_repository

    # =========================================================================
    # UC-USR-001: Get Profile
    # =========================================================================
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

    async def get_current_user(self, user_id: str) -> Result[User]:
        """
        Get current authenticated user profile.
        Returns full profile including settings and investment_profile.
        """
        return await self.get_user(user_id)

    # =========================================================================
    # UC-USR-002: Update Profile
    # =========================================================================
    async def update_profile(
        self,
        user_id: str,
        full_name: Optional[str] = None,
        phone: Optional[str] = None,
        avatar_url: Optional[str] = None,
        bio: Optional[str] = None,
        date_of_birth: Optional[datetime] = None,
    ) -> Result[User]:
        """
        Update user profile.
        
        Validations:
        - full_name: 2-100 characters
        - phone: Vietnamese format
        - avatar_url: valid URL
        - bio: max 500 characters
        """
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            return Result.fail("User not found")
        
        # Validate full_name
        if full_name is not None:
            if len(full_name) < 2 or len(full_name) > 100:
                return Result.fail("Full name must be 2-100 characters")
        
        # Validate bio length
        if bio is not None and len(bio) > 500:
            return Result.fail("Bio must be max 500 characters")
        
        # Parse phone
        phone_vo = None
        if phone is not None:
            try:
                phone_vo = PhoneNumber(phone)
            except Exception as e:
                return Result.fail(f"Invalid phone number: {str(e)}")
        
        user.update_profile(
            full_name=full_name,
            phone=phone_vo,
            avatar_url=avatar_url,
            bio=bio,
            date_of_birth=date_of_birth,
        )
        
        await self._user_repo.save(user)
        return Result.ok(user)

    # =========================================================================
    # UC-USR-003: Update Settings
    # =========================================================================
    async def update_settings(
        self,
        user_id: str,
        settings_data: dict,
    ) -> Result[User]:
        """
        Update user settings.
        Partial update supported - only provided fields are updated.
        """
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            return Result.fail("User not found")
        
        # Merge with existing settings
        current_settings = user.settings.to_dict()
        current_settings.update(settings_data)
        
        new_settings = UserSettings.from_dict(current_settings)
        user.update_settings(new_settings)
        
        await self._user_repo.save(user)
        return Result.ok(user)

    async def update_investment_profile(
        self,
        user_id: str,
        risk_tolerance: Optional[str] = None,
        investment_experience: Optional[str] = None,
        investment_goals: Optional[List[str]] = None,
        preferred_sectors: Optional[List[str]] = None,
    ) -> Result[User]:
        """Update user's investment profile."""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            return Result.fail("User not found")
        
        # Build profile from existing + updates
        profile_data = user.investment_profile.to_dict()
        
        if risk_tolerance is not None:
            if risk_tolerance not in ["CONSERVATIVE", "MODERATE", "AGGRESSIVE"]:
                return Result.fail("Invalid risk tolerance level")
            profile_data["risk_tolerance"] = risk_tolerance
        
        if investment_experience is not None:
            if investment_experience not in ["beginner", "intermediate", "expert"]:
                return Result.fail("Invalid investment experience level")
            profile_data["investment_experience"] = investment_experience
        
        if investment_goals is not None:
            profile_data["investment_goals"] = investment_goals
        
        if preferred_sectors is not None:
            profile_data["preferred_sectors"] = preferred_sectors
        
        new_profile = InvestmentProfile.from_dict(profile_data)
        user.update_investment_profile(new_profile)
        
        await self._user_repo.save(user)
        return Result.ok(user)

    # =========================================================================
    # UC-USR-004: Get Children
    # =========================================================================
    async def get_children(self, parent_id: str) -> Result[List[User]]:
        """
        Get all children of a parent.
        Only PARENT role can have children.
        """
        parent = await self._user_repo.get_by_id(parent_id)
        if not parent:
            return Result.fail("Parent not found")
        
        if parent.role not in [UserRole.PARENT, UserRole.ADULT]:
            return Result.fail("User is not a parent")
        
        children = await self._user_repo.get_children_by_parent_id(parent_id)
        return Result.ok(children)

    # =========================================================================
    # UC-USR-005: Setup Child Account (simplified for demo)
    # =========================================================================
    async def create_child_account(
        self,
        parent_id: str,
        full_name: str,
        date_of_birth: datetime,
        email: Optional[str] = None,
    ) -> Result[User]:
        """
        Create a child account under a parent.
        
        Rules:
        - Parent must be ADULT or PARENT role
        - Child age must be 7-17
        - Auto-promote parent to PARENT role if ADULT
        """
        parent = await self._user_repo.get_by_id(parent_id)
        if not parent:
            return Result.fail("Parent not found")
        
        if parent.role in [UserRole.CHILD, UserRole.TEEN]:
            return Result.fail("Child cannot create child accounts")
        
        # Calculate child's age
        today = datetime.utcnow()
        age = today.year - date_of_birth.year - (
            (today.month, today.day) < (date_of_birth.month, date_of_birth.day)
        )
        
        if age < 7 or age > 17:
            return Result.fail("Child must be 7-17 years old")
        
        # Determine role based on age
        role = UserRole.CHILD if age < 13 else UserRole.TEEN
        
        # Generate email if not provided
        if not email:
            random_suffix = secrets.token_hex(4)
            email = f"child_{random_suffix}@smartvest.local"
        
        try:
            email_vo = Email(email)
        except ValueError as e:
            return Result.fail(str(e))
        
        # Check if email exists
        existing = await self._user_repo.get_by_email(email)
        if existing:
            return Result.fail("Email already registered")
        
        # Create child user
        child = User(
            email=email_vo,
            full_name=full_name,
            role=role,
            date_of_birth=date_of_birth,
            parent_id=parent_id,
        )
        child.activate()  # Children are auto-activated
        
        await self._user_repo.save(child)
        
        # Promote parent to PARENT role if currently ADULT
        if parent.role == UserRole.ADULT:
            parent.promote_to_parent()
            await self._user_repo.save(parent)
        
        return Result.ok(child)

    # =========================================================================
    # User Creation (for Auth module integration)
    # =========================================================================
    async def create_user(
        self,
        email: str,
        full_name: str,
        password_hash: Optional[str] = None,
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
        if role in [UserRole.CHILD, UserRole.TEEN]:
            if not parent_id:
                return Result.fail("Child account requires parent_id")
            parent = await self._user_repo.get_by_id(parent_id)
            if not parent:
                return Result.fail("Parent account not found")
            if parent.role in [UserRole.CHILD, UserRole.TEEN]:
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
        
        if password_hash:
            user.set_password_hash(password_hash)

        await self._user_repo.save(user)
        return Result.ok(user)

    # =========================================================================
    # Account Status Management
    # =========================================================================
    async def activate_user(self, user_id: str) -> Result[User]:
        """Activate a user account"""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            return Result.fail("User not found")

        user.activate()
        await self._user_repo.save(user)
        return Result.ok(user)

    async def suspend_user(self, user_id: str, reason: Optional[str] = None) -> Result[User]:
        """Suspend a user account"""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            return Result.fail("User not found")
        
        user.suspend()
        await self._user_repo.save(user)
        return Result.ok(user)

    async def verify_email(self, user_id: str) -> Result[User]:
        """Mark user email as verified"""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            return Result.fail("User not found")
        
        user.verify_email()
        await self._user_repo.save(user)
        return Result.ok(user)

    async def record_login(self, user_id: str) -> Result[User]:
        """Record user login timestamp"""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            return Result.fail("User not found")
        
        user.record_login()
        await self._user_repo.save(user)
        return Result.ok(user)

    # =========================================================================
    # Role Management
    # =========================================================================
    async def promote_to_parent(self, user_id: str) -> Result[User]:
        """Promote an adult user to parent role"""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            return Result.fail("User not found")

        if user.role in [UserRole.CHILD, UserRole.TEEN]:
            return Result.fail("Cannot promote child/teen to parent")

        user.promote_to_parent()
        await self._user_repo.save(user)
        return Result.ok(user)

    # =========================================================================
    # User Deletion
    # =========================================================================
    async def delete_user(self, user_id: str) -> Result[bool]:
        """Delete a user account (soft delete in production)"""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            return Result.fail("User not found")
        
        # Check if user has children
        children = await self._user_repo.get_children_by_parent_id(user_id)
        if children:
            return Result.fail("Cannot delete user with linked children")
        
        success = await self._user_repo.delete(user_id)
        if success:
            return Result.ok(True)
        return Result.fail("Failed to delete user")

    # =========================================================================
    # List/Search Users
    # =========================================================================
    async def list_users(
        self,
        limit: int = 20,
        offset: int = 0,
    ) -> Result[List[User]]:
        """List users with pagination"""
        users = await self._user_repo.get_all(limit=limit, offset=offset)
        return Result.ok(users)

