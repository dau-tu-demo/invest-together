"""
Domain Models - Group and Voting related entities
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List, Dict, Set
from enum import Enum
from uuid import uuid4

from src.core.base import Entity, AggregateRoot


class GroupType(str, Enum):
    """Type of investment group"""

    FRIENDS = "FRIENDS"  # Social Squad
    COUPLE = "COUPLE"  # Serious Partners
    FAMILY = "FAMILY"  # Family with parent-child
    COMMUNITY = "COMMUNITY"  # KOL & Followers


class VotingMechanism(str, Enum):
    """Voting mechanism for group decisions"""

    UNANIMOUS = "UNANIMOUS"  # 100% approval required
    MAJORITY = "MAJORITY"  # >50% approval
    FOLLOW_LEADER = "FOLLOW_LEADER"  # Leader decides, others can veto


class MemberRole(str, Enum):
    """Role of a member within a group"""

    OWNER = "OWNER"  # Group creator
    LEADER = "LEADER"  # Can propose trades
    MEMBER = "MEMBER"  # Regular member
    FOLLOWER = "FOLLOWER"  # Can only follow (for community)
    CHILD = "CHILD"  # Child member (restricted)


class AllocationMethod(str, Enum):
    """How to split orders among members"""

    EQUAL_AMOUNT = "EQUAL_AMOUNT"  # Each contributes same VND
    EQUAL_PERCENT = "EQUAL_PERCENT"  # Each contributes same % of their NAV
    CUSTOM = "CUSTOM"  # Custom per-member allocation


@dataclass
class GroupMember:
    """A member of a group"""

    user_id: str
    role: MemberRole
    broker_account_id: Optional[str]  # Linked broker account for this group
    allocation_percent: float  # Default allocation percentage
    daily_limit: Optional[float]  # Daily spending limit (for children)
    joined_at: datetime
    is_active: bool = True

    def to_dict(self) -> dict:
        return {
            "user_id": self.user_id,
            "role": self.role.value,
            "broker_account_id": self.broker_account_id,
            "allocation_percent": self.allocation_percent,
            "daily_limit": self.daily_limit,
            "joined_at": self.joined_at.isoformat(),
            "is_active": self.is_active,
        }


@dataclass
class GroupSettings:
    """Settings for a group"""

    voting_mechanism: VotingMechanism
    allocation_method: AllocationMethod
    majority_threshold: float = 0.5  # For MAJORITY voting
    veto_window_seconds: int = 30  # For FOLLOW_LEADER
    require_broker_link: bool = True  # Require linked broker account
    blacklist_symbols: List[str] = None  # Symbols that cannot be traded
    max_position_percent: float = 0.2  # Max % of NAV per position

    def __post_init__(self):
        if self.blacklist_symbols is None:
            self.blacklist_symbols = []

    def to_dict(self) -> dict:
        return {
            "voting_mechanism": self.voting_mechanism.value,
            "allocation_method": self.allocation_method.value,
            "majority_threshold": self.majority_threshold,
            "veto_window_seconds": self.veto_window_seconds,
            "require_broker_link": self.require_broker_link,
            "blacklist_symbols": self.blacklist_symbols,
            "max_position_percent": self.max_position_percent,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "GroupSettings":
        return cls(
            voting_mechanism=VotingMechanism(data["voting_mechanism"]),
            allocation_method=AllocationMethod(data["allocation_method"]),
            majority_threshold=data.get("majority_threshold", 0.5),
            veto_window_seconds=data.get("veto_window_seconds", 30),
            require_broker_link=data.get("require_broker_link", True),
            blacklist_symbols=data.get("blacklist_symbols", []),
            max_position_percent=data.get("max_position_percent", 0.2),
        )

    @classmethod
    def default_for_type(cls, group_type: GroupType) -> "GroupSettings":
        """Create default settings based on group type"""
        if group_type == GroupType.COUPLE:
            return cls(
                voting_mechanism=VotingMechanism.UNANIMOUS,
                allocation_method=AllocationMethod.EQUAL_PERCENT,
            )
        elif group_type == GroupType.FAMILY:
            return cls(
                voting_mechanism=VotingMechanism.FOLLOW_LEADER,
                allocation_method=AllocationMethod.CUSTOM,
                veto_window_seconds=0,  # Parents don't need veto window
            )
        elif group_type == GroupType.COMMUNITY:
            return cls(
                voting_mechanism=VotingMechanism.FOLLOW_LEADER,
                allocation_method=AllocationMethod.EQUAL_PERCENT,
                veto_window_seconds=30,
            )
        else:  # FRIENDS
            return cls(
                voting_mechanism=VotingMechanism.MAJORITY,
                allocation_method=AllocationMethod.EQUAL_AMOUNT,
            )


class Group(AggregateRoot):
    """
    Investment Group aggregate root.
    Represents a group of users investing together.
    """

    def __init__(
        self,
        name: str,
        group_type: GroupType,
        owner_id: str,
        settings: Optional[GroupSettings] = None,
        description: Optional[str] = None,
        id: Optional[str] = None,
    ):
        super().__init__(id)
        self._name = name
        self._group_type = group_type
        self._owner_id = owner_id
        self._description = description
        self._settings = settings or GroupSettings.default_for_type(group_type)
        self._members: Dict[str, GroupMember] = {}
        self._is_active = True
        self._ledger_id: Optional[str] = None

        # Add owner as first member
        self._add_member(
            user_id=owner_id, role=MemberRole.OWNER, allocation_percent=100.0
        )

    @property
    def name(self) -> str:
        return self._name

    @property
    def group_type(self) -> GroupType:
        return self._group_type

    @property
    def owner_id(self) -> str:
        return self._owner_id

    @property
    def description(self) -> Optional[str]:
        return self._description

    @property
    def settings(self) -> GroupSettings:
        return self._settings

    @property
    def is_active(self) -> bool:
        return self._is_active

    @property
    def ledger_id(self) -> Optional[str]:
        return self._ledger_id

    @property
    def member_count(self) -> int:
        return len([m for m in self._members.values() if m.is_active])

    @property
    def members(self) -> List[GroupMember]:
        return list(self._members.values())

    @property
    def active_members(self) -> List[GroupMember]:
        return [m for m in self._members.values() if m.is_active]

    def set_ledger_id(self, ledger_id: str) -> None:
        """Link a virtual ledger to this group"""
        self._ledger_id = ledger_id
        self.touch()

    def get_member(self, user_id: str) -> Optional[GroupMember]:
        """Get a member by user ID"""
        return self._members.get(user_id)

    def is_member(self, user_id: str) -> bool:
        """Check if user is a member"""
        member = self._members.get(user_id)
        return member is not None and member.is_active

    def is_owner(self, user_id: str) -> bool:
        """Check if user is the owner"""
        return self._owner_id == user_id

    def is_leader(self, user_id: str) -> bool:
        """Check if user is a leader (owner or leader role)"""
        member = self._members.get(user_id)
        if not member or not member.is_active:
            return False
        return member.role in [MemberRole.OWNER, MemberRole.LEADER]

    def _add_member(
        self,
        user_id: str,
        role: MemberRole,
        allocation_percent: float,
        broker_account_id: Optional[str] = None,
        daily_limit: Optional[float] = None,
    ) -> None:
        """Internal method to add a member"""
        self._members[user_id] = GroupMember(
            user_id=user_id,
            role=role,
            broker_account_id=broker_account_id,
            allocation_percent=allocation_percent,
            daily_limit=daily_limit,
            joined_at=datetime.utcnow(),
        )

    def add_member(
        self,
        user_id: str,
        role: MemberRole = MemberRole.MEMBER,
        allocation_percent: float = 0.0,
        broker_account_id: Optional[str] = None,
        daily_limit: Optional[float] = None,
    ) -> bool:
        """Add a new member to the group"""
        if user_id in self._members:
            return False

        self._add_member(
            user_id=user_id,
            role=role,
            allocation_percent=allocation_percent,
            broker_account_id=broker_account_id,
            daily_limit=daily_limit,
        )

        # Rebalance allocations
        self._rebalance_allocations()
        self.touch()
        return True

    def remove_member(self, user_id: str) -> bool:
        """Remove a member from the group"""
        if user_id == self._owner_id:
            return False  # Cannot remove owner

        if user_id not in self._members:
            return False

        self._members[user_id].is_active = False
        self._rebalance_allocations()
        self.touch()
        return True

    def update_member_role(self, user_id: str, role: MemberRole) -> bool:
        """Update a member's role"""
        if user_id not in self._members:
            return False
        if user_id == self._owner_id and role != MemberRole.OWNER:
            return False  # Cannot change owner's role

        member = self._members[user_id]
        self._members[user_id] = GroupMember(
            user_id=member.user_id,
            role=role,
            broker_account_id=member.broker_account_id,
            allocation_percent=member.allocation_percent,
            daily_limit=member.daily_limit,
            joined_at=member.joined_at,
            is_active=member.is_active,
        )
        self.touch()
        return True

    def link_broker_account(self, user_id: str, broker_account_id: str) -> bool:
        """Link a broker account to a member"""
        if user_id not in self._members:
            return False

        member = self._members[user_id]
        self._members[user_id] = GroupMember(
            user_id=member.user_id,
            role=member.role,
            broker_account_id=broker_account_id,
            allocation_percent=member.allocation_percent,
            daily_limit=member.daily_limit,
            joined_at=member.joined_at,
            is_active=member.is_active,
        )
        self.touch()
        return True

    def update_allocation(self, user_id: str, allocation_percent: float) -> bool:
        """Update a member's allocation percentage"""
        if user_id not in self._members:
            return False

        member = self._members[user_id]
        self._members[user_id] = GroupMember(
            user_id=member.user_id,
            role=member.role,
            broker_account_id=member.broker_account_id,
            allocation_percent=allocation_percent,
            daily_limit=member.daily_limit,
            joined_at=member.joined_at,
            is_active=member.is_active,
        )
        self.touch()
        return True

    def set_child_daily_limit(self, user_id: str, daily_limit: float) -> bool:
        """Set daily spending limit for a child member"""
        if user_id not in self._members:
            return False

        member = self._members[user_id]
        if member.role != MemberRole.CHILD:
            return False

        self._members[user_id] = GroupMember(
            user_id=member.user_id,
            role=member.role,
            broker_account_id=member.broker_account_id,
            allocation_percent=member.allocation_percent,
            daily_limit=daily_limit,
            joined_at=member.joined_at,
            is_active=member.is_active,
        )
        self.touch()
        return True

    def update_settings(self, settings: GroupSettings) -> None:
        """Update group settings"""
        self._settings = settings
        self.touch()

    def is_symbol_allowed(self, symbol: str) -> bool:
        """Check if a symbol is allowed (not blacklisted)"""
        return symbol not in self._settings.blacklist_symbols

    def _rebalance_allocations(self) -> None:
        """Rebalance allocation percentages among active members"""
        active_members = self.active_members
        if not active_members:
            return

        if self._settings.allocation_method == AllocationMethod.EQUAL_PERCENT:
            equal_percent = 100.0 / len(active_members)
            for member in active_members:
                self._members[member.user_id] = GroupMember(
                    user_id=member.user_id,
                    role=member.role,
                    broker_account_id=member.broker_account_id,
                    allocation_percent=equal_percent,
                    daily_limit=member.daily_limit,
                    joined_at=member.joined_at,
                    is_active=member.is_active,
                )

    def deactivate(self) -> None:
        """Deactivate the group"""
        self._is_active = False
        self.touch()

    def activate(self) -> None:
        """Activate the group"""
        self._is_active = True
        self.touch()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self._name,
            "group_type": self._group_type.value,
            "owner_id": self._owner_id,
            "description": self._description,
            "settings": self._settings.to_dict(),
            "members": [m.to_dict() for m in self._members.values()],
            "member_count": self.member_count,
            "is_active": self._is_active,
            "ledger_id": self._ledger_id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Group":
        group = cls(
            id=data.get("id"),
            name=data["name"],
            group_type=GroupType(data["group_type"]),
            owner_id=data["owner_id"],
            settings=(
                GroupSettings.from_dict(data["settings"])
                if data.get("settings")
                else None
            ),
            description=data.get("description"),
        )
        group._is_active = data.get("is_active", True)
        group._ledger_id = data.get("ledger_id")

        # Restore members (skip owner as they're added in __init__)
        for member_data in data.get("members", []):
            if member_data["user_id"] != data["owner_id"]:
                group._members[member_data["user_id"]] = GroupMember(
                    user_id=member_data["user_id"],
                    role=MemberRole(member_data["role"]),
                    broker_account_id=member_data.get("broker_account_id"),
                    allocation_percent=member_data.get("allocation_percent", 0),
                    daily_limit=member_data.get("daily_limit"),
                    joined_at=datetime.fromisoformat(member_data["joined_at"]),
                    is_active=member_data.get("is_active", True),
                )

        return group
