"""
Domain Models - User and Authentication related entities
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
from enum import Enum

from src.core.base import Entity, AggregateRoot, ValueObject


class UserRole(str, Enum):
    """User roles in the system"""

    ADULT = "ADULT"
    PARENT = "PARENT"
    CHILD = "CHILD"  # 7-17 years old
    ADMIN = "ADMIN"


class AccountStatus(str, Enum):
    """User account status"""

    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    SUSPENDED = "SUSPENDED"
    PENDING_VERIFICATION = "PENDING_VERIFICATION"


@dataclass(frozen=True)
class Email(ValueObject):
    """Email value object with validation"""

    value: str

    def __post_init__(self):
        if not self.value or "@" not in self.value:
            raise ValueError(f"Invalid email: {self.value}")

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Email):
            return False
        return self.value.lower() == other.value.lower()

    def __hash__(self) -> int:
        return hash(self.value.lower())

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class PhoneNumber(ValueObject):
    """Phone number value object"""

    value: str
    country_code: str = "+84"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, PhoneNumber):
            return False
        return self.full_number == other.full_number

    def __hash__(self) -> int:
        return hash(self.full_number)

    @property
    def full_number(self) -> str:
        return f"{self.country_code}{self.value.lstrip('0')}"

    def __str__(self) -> str:
        return self.full_number


class User(AggregateRoot):
    """
    User aggregate root.
    Central entity for user identity and profile.
    """

    def __init__(
        self,
        email: Email,
        full_name: str,
        role: UserRole = UserRole.ADULT,
        phone: Optional[PhoneNumber] = None,
        date_of_birth: Optional[datetime] = None,
        parent_id: Optional[str] = None,  # For child accounts
        id: Optional[str] = None,
    ):
        super().__init__(id)
        self._email = email
        self._full_name = full_name
        self._role = role
        self._phone = phone
        self._date_of_birth = date_of_birth
        self._parent_id = parent_id
        self._status = AccountStatus.PENDING_VERIFICATION
        self._broker_accounts: List[str] = []  # References to BrokerAccount IDs
        self._group_ids: List[str] = []  # References to Group IDs

    @property
    def email(self) -> Email:
        return self._email

    @property
    def full_name(self) -> str:
        return self._full_name

    @property
    def role(self) -> UserRole:
        return self._role

    @property
    def phone(self) -> Optional[PhoneNumber]:
        return self._phone

    @property
    def date_of_birth(self) -> Optional[datetime]:
        return self._date_of_birth

    @property
    def parent_id(self) -> Optional[str]:
        return self._parent_id

    @property
    def status(self) -> AccountStatus:
        return self._status

    @property
    def broker_account_ids(self) -> List[str]:
        return self._broker_accounts.copy()

    @property
    def group_ids(self) -> List[str]:
        return self._group_ids.copy()

    @property
    def is_child(self) -> bool:
        return self._role == UserRole.CHILD

    @property
    def is_parent(self) -> bool:
        return self._role == UserRole.PARENT

    @property
    def age(self) -> Optional[int]:
        if not self._date_of_birth:
            return None
        today = datetime.utcnow()
        return (
            today.year
            - self._date_of_birth.year
            - (
                (today.month, today.day)
                < (self._date_of_birth.month, self._date_of_birth.day)
            )
        )

    def activate(self) -> None:
        """Activate user account"""
        self._status = AccountStatus.ACTIVE
        self.touch()

    def suspend(self) -> None:
        """Suspend user account"""
        self._status = AccountStatus.SUSPENDED
        self.touch()

    def add_broker_account(self, account_id: str) -> None:
        """Link a broker account to this user"""
        if account_id not in self._broker_accounts:
            self._broker_accounts.append(account_id)
            self.touch()

    def remove_broker_account(self, account_id: str) -> None:
        """Unlink a broker account from this user"""
        if account_id in self._broker_accounts:
            self._broker_accounts.remove(account_id)
            self.touch()

    def join_group(self, group_id: str) -> None:
        """Join a group"""
        if group_id not in self._group_ids:
            self._group_ids.append(group_id)
            self.touch()

    def leave_group(self, group_id: str) -> None:
        """Leave a group"""
        if group_id in self._group_ids:
            self._group_ids.remove(group_id)
            self.touch()

    def update_profile(
        self, full_name: Optional[str] = None, phone: Optional[PhoneNumber] = None
    ) -> None:
        """Update user profile"""
        if full_name:
            self._full_name = full_name
        if phone:
            self._phone = phone
        self.touch()

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization"""
        return {
            "id": self.id,
            "email": str(self._email),
            "full_name": self._full_name,
            "role": self._role.value,
            "phone": str(self._phone) if self._phone else None,
            "date_of_birth": (
                self._date_of_birth.isoformat() if self._date_of_birth else None
            ),
            "parent_id": self._parent_id,
            "status": self._status.value,
            "broker_account_ids": self._broker_accounts,
            "group_ids": self._group_ids,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        """Create User from dictionary"""
        user = cls(
            id=data.get("id"),
            email=Email(data["email"]),
            full_name=data["full_name"],
            role=UserRole(data.get("role", "ADULT")),
            phone=PhoneNumber(data["phone"]) if data.get("phone") else None,
            date_of_birth=(
                datetime.fromisoformat(data["date_of_birth"])
                if data.get("date_of_birth")
                else None
            ),
            parent_id=data.get("parent_id"),
        )
        user._status = AccountStatus(data.get("status", "PENDING_VERIFICATION"))
        user._broker_accounts = data.get("broker_account_ids", [])
        user._group_ids = data.get("group_ids", [])
        return user
