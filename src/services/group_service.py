"""
Group Service.
Handles investment group management.
"""

from typing import Optional, List, Dict
from datetime import datetime

from src.core.base import Result
from src.domain.group import (
    Group,
    GroupType,
    GroupSettings,
    GroupMember,
    MemberRole,
    VotingMechanism,
    AllocationMethod,
)
from src.infrastructure.repositories import (
    InMemoryGroupRepository,
    InMemoryUserRepository,
)


class GroupService:
    """
    Service for group management.
    Follows Single Responsibility Principle.
    """

    def __init__(
        self,
        group_repository: InMemoryGroupRepository,
        user_repository: InMemoryUserRepository,
    ):
        self._group_repo = group_repository
        self._user_repo = user_repository

    async def create_group(
        self,
        name: str,
        group_type: GroupType,
        owner_id: str,
        description: Optional[str] = None,
        settings: Optional[GroupSettings] = None,
    ) -> Result[Group]:
        """Create a new investment group"""
        # Validate owner exists
        owner = await self._user_repo.get_by_id(owner_id)
        if not owner:
            return Result.fail("Owner user not found")

        # Create group with default settings for type if not provided
        group = Group(
            name=name,
            group_type=group_type,
            owner_id=owner_id,
            description=description,
            settings=settings,
        )

        # Update user's group list
        owner.join_group(group.id)
        await self._user_repo.save(owner)

        await self._group_repo.save(group)
        return Result.ok(group)

    async def get_group(self, group_id: str) -> Result[Group]:
        """Get group by ID"""
        group = await self._group_repo.get_by_id(group_id)
        if not group:
            return Result.fail("Group not found")
        return Result.ok(group)

    async def get_user_groups(self, user_id: str) -> List[Group]:
        """Get all groups for a user"""
        return await self._group_repo.get_by_user_id(user_id)

    async def add_member(
        self,
        group_id: str,
        user_id: str,
        role: MemberRole = MemberRole.MEMBER,
        added_by: Optional[str] = None,
    ) -> Result[Group]:
        """Add a member to a group"""
        group = await self._group_repo.get_by_id(group_id)
        if not group:
            return Result.fail("Group not found")

        # Validate user exists
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            return Result.fail("User not found")

        # Validate permissions (only owner/leader can add)
        if added_by and not group.is_leader(added_by):
            return Result.fail("Only group leaders can add members")

        # Check if already a member
        if group.is_member(user_id):
            return Result.fail("User is already a member")

        # Determine role based on group type and user role
        if group.group_type == GroupType.FAMILY and user.is_child:
            role = MemberRole.CHILD

        # Add member
        success = group.add_member(
            user_id=user_id, role=role, allocation_percent=0  # Will be rebalanced
        )

        if not success:
            return Result.fail("Failed to add member")

        # Update user's group list
        user.join_group(group_id)
        await self._user_repo.save(user)

        await self._group_repo.save(group)
        return Result.ok(group)

    async def remove_member(
        self, group_id: str, user_id: str, removed_by: str
    ) -> Result[Group]:
        """Remove a member from a group"""
        group = await self._group_repo.get_by_id(group_id)
        if not group:
            return Result.fail("Group not found")

        # Only owner can remove members
        if not group.is_owner(removed_by):
            return Result.fail("Only group owner can remove members")

        # Cannot remove owner
        if group.is_owner(user_id):
            return Result.fail("Cannot remove group owner")

        success = group.remove_member(user_id)
        if not success:
            return Result.fail("Failed to remove member")

        # Update user's group list
        user = await self._user_repo.get_by_id(user_id)
        if user:
            user.leave_group(group_id)
            await self._user_repo.save(user)

        await self._group_repo.save(group)
        return Result.ok(group)

    async def update_member_role(
        self, group_id: str, user_id: str, new_role: MemberRole, updated_by: str
    ) -> Result[Group]:
        """Update a member's role"""
        group = await self._group_repo.get_by_id(group_id)
        if not group:
            return Result.fail("Group not found")

        # Only owner can change roles
        if not group.is_owner(updated_by):
            return Result.fail("Only group owner can change roles")

        success = group.update_member_role(user_id, new_role)
        if not success:
            return Result.fail("Failed to update role")

        await self._group_repo.save(group)
        return Result.ok(group)

    async def link_broker_account(
        self, group_id: str, user_id: str, broker_account_id: str
    ) -> Result[Group]:
        """Link a broker account to a group member"""
        group = await self._group_repo.get_by_id(group_id)
        if not group:
            return Result.fail("Group not found")

        if not group.is_member(user_id):
            return Result.fail("User is not a member of this group")

        success = group.link_broker_account(user_id, broker_account_id)
        if not success:
            return Result.fail("Failed to link broker account")

        await self._group_repo.save(group)
        return Result.ok(group)

    async def update_settings(
        self, group_id: str, settings: GroupSettings, updated_by: str
    ) -> Result[Group]:
        """Update group settings"""
        group = await self._group_repo.get_by_id(group_id)
        if not group:
            return Result.fail("Group not found")

        if not group.is_owner(updated_by):
            return Result.fail("Only group owner can update settings")

        group.update_settings(settings)
        await self._group_repo.save(group)
        return Result.ok(group)

    async def set_child_daily_limit(
        self, group_id: str, child_user_id: str, daily_limit: float, set_by: str
    ) -> Result[Group]:
        """Set daily spending limit for a child member"""
        group = await self._group_repo.get_by_id(group_id)
        if not group:
            return Result.fail("Group not found")

        # Only parent/owner can set limits
        if not group.is_leader(set_by):
            return Result.fail("Only group leaders can set daily limits")

        success = group.set_child_daily_limit(child_user_id, daily_limit)
        if not success:
            return Result.fail(
                "Failed to set daily limit (user may not be a child member)"
            )

        await self._group_repo.save(group)
        return Result.ok(group)

    async def get_group_members_with_details(self, group_id: str) -> Result[List[Dict]]:
        """Get all group members with user details"""
        group = await self._group_repo.get_by_id(group_id)
        if not group:
            return Result.fail("Group not found")

        members_with_details = []
        for member in group.active_members:
            user = await self._user_repo.get_by_id(member.user_id)
            if user:
                members_with_details.append(
                    {
                        **member.to_dict(),
                        "full_name": user.full_name,
                        "email": str(user.email),
                        "user_role": user.role.value,
                    }
                )

        return Result.ok(members_with_details)

    async def create_family_group(
        self, name: str, parent_id: str, description: Optional[str] = None
    ) -> Result[Group]:
        """
        Create a family group with parent as owner.
        Automatically sets up family-appropriate settings.
        """
        # Validate parent exists and has parent role
        parent = await self._user_repo.get_by_id(parent_id)
        if not parent:
            return Result.fail("Parent user not found")

        if parent.role not in [UserRole.PARENT, UserRole.ADULT]:
            return Result.fail("Only parents can create family groups")

        # Promote to parent if needed
        if parent.role == UserRole.ADULT:
            parent._role = UserRole.PARENT
            parent.touch()
            await self._user_repo.save(parent)

        # Create with family settings
        settings = GroupSettings(
            voting_mechanism=VotingMechanism.FOLLOW_LEADER,
            allocation_method=AllocationMethod.CUSTOM,
            veto_window_seconds=0,  # No veto for family
            require_broker_link=False,  # Children don't need broker accounts
            max_position_percent=0.3,
        )

        return await self.create_group(
            name=name,
            group_type=GroupType.FAMILY,
            owner_id=parent_id,
            description=description,
            settings=settings,
        )

    async def add_child_to_family(
        self,
        group_id: str,
        child_id: str,
        daily_limit: float = 1_000_000,  # Default 1M VND
    ) -> Result[Group]:
        """Add a child to a family group"""
        group = await self._group_repo.get_by_id(group_id)
        if not group:
            return Result.fail("Group not found")

        if group.group_type != GroupType.FAMILY:
            return Result.fail("This is not a family group")

        child = await self._user_repo.get_by_id(child_id)
        if not child:
            return Result.fail("Child user not found")

        if child.role != UserRole.CHILD:
            return Result.fail("User is not a child account")

        # Add child with limited permissions
        success = group.add_member(
            user_id=child_id, role=MemberRole.CHILD, daily_limit=daily_limit
        )

        if not success:
            return Result.fail("Failed to add child")

        # Update child's group list
        child.join_group(group_id)
        await self._user_repo.save(child)

        await self._group_repo.save(group)
        return Result.ok(group)


# Import UserRole for validation
from src.domain.user import UserRole
