"""
Domain Models - User and Authentication related entities
Based on 02-USER-MODULE.md requirements
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum

from src.core.base import Entity, AggregateRoot, ValueObject


class UserRole(str, Enum):
    """User roles in the system"""

    ADULT = "ADULT"
    PARENT = "PARENT"
    CHILD = "CHILD"  # 7-12 years old
    TEEN = "TEEN"   # 13-17 years old
    ADMIN = "ADMIN"


class AccountStatus(str, Enum):
    """User account status"""

    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    SUSPENDED = "SUSPENDED"
    PENDING_VERIFICATION = "PENDING_VERIFICATION"


class RiskTolerance(str, Enum):
    """Risk tolerance level for investment profile"""
    CONSERVATIVE = "CONSERVATIVE"
    MODERATE = "MODERATE"
    AGGRESSIVE = "AGGRESSIVE"


@dataclass
class UserSettings:
    """User settings and preferences (UC-USR-003)"""
    
    # Notification settings
    push_enabled: bool = True
    email_notifications: bool = True
    sms_notifications: bool = False
    
    # Theme
    theme: str = "light"  # light, dark, system
    language: str = "vi"  # vi, en
    
    # Trading defaults
    default_order_type: str = "LIMIT"  # LIMIT, MARKET
    confirm_before_order: bool = True
    show_portfolio_value: bool = True
    
    # Privacy
    profile_visibility: str = "friends"  # public, friends, private
    show_real_name_in_groups: bool = True
    
    # Kids Mode specific
    kids_mode_enabled: bool = False
    daily_login_reminder: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "push_enabled": self.push_enabled,
            "email_notifications": self.email_notifications,
            "sms_notifications": self.sms_notifications,
            "theme": self.theme,
            "language": self.language,
            "default_order_type": self.default_order_type,
            "confirm_before_order": self.confirm_before_order,
            "show_portfolio_value": self.show_portfolio_value,
            "profile_visibility": self.profile_visibility,
            "show_real_name_in_groups": self.show_real_name_in_groups,
            "kids_mode_enabled": self.kids_mode_enabled,
            "daily_login_reminder": self.daily_login_reminder,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "UserSettings":
        return cls(
            push_enabled=data.get("push_enabled", True),
            email_notifications=data.get("email_notifications", True),
            sms_notifications=data.get("sms_notifications", False),
            theme=data.get("theme", "light"),
            language=data.get("language", "vi"),
            default_order_type=data.get("default_order_type", "LIMIT"),
            confirm_before_order=data.get("confirm_before_order", True),
            show_portfolio_value=data.get("show_portfolio_value", True),
            profile_visibility=data.get("profile_visibility", "friends"),
            show_real_name_in_groups=data.get("show_real_name_in_groups", True),
            kids_mode_enabled=data.get("kids_mode_enabled", False),
            daily_login_reminder=data.get("daily_login_reminder", False),
        )


@dataclass
class InvestmentProfile:
    """User investment profile (UC-USR-003)"""
    
    risk_tolerance: RiskTolerance = RiskTolerance.MODERATE
    investment_experience: str = "beginner"  # beginner, intermediate, expert
    investment_goals: List[str] = field(default_factory=lambda: ["long_term_growth"])
    preferred_sectors: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "risk_tolerance": self.risk_tolerance.value,
            "investment_experience": self.investment_experience,
            "investment_goals": self.investment_goals,
            "preferred_sectors": self.preferred_sectors,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "InvestmentProfile":
        return cls(
            risk_tolerance=RiskTolerance(data.get("risk_tolerance", "MODERATE")),
            investment_experience=data.get("investment_experience", "beginner"),
            investment_goals=data.get("investment_goals", ["long_term_growth"]),
            preferred_sectors=data.get("preferred_sectors", []),
        )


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
    User aggregate root (based on 02-USER-MODULE.md).
    Central entity for user identity and profile.
    
    Supports:
    - UC-USR-001: Get Profile
    - UC-USR-002: Update Profile
    - UC-USR-003: Update Settings
    - UC-USR-004: Get Children (for PARENT)
    """

    def __init__(
        self,
        email: Email,
        full_name: str,
        role: UserRole = UserRole.ADULT,
        phone: Optional[PhoneNumber] = None,
        date_of_birth: Optional[datetime] = None,
        parent_id: Optional[str] = None,  # For child accounts
        avatar_url: Optional[str] = None,
        bio: Optional[str] = None,
        id: Optional[str] = None,
    ):
        super().__init__(id)
        self._email = email
        self._full_name = full_name
        self._role = role
        self._phone = phone
        self._date_of_birth = date_of_birth
        self._parent_id = parent_id
        self._avatar_url = avatar_url
        self._bio = bio
        self._status = AccountStatus.PENDING_VERIFICATION
        self._broker_accounts: List[str] = []  # References to BrokerAccount IDs
        self._group_ids: List[str] = []  # References to Group IDs
        self._settings = UserSettings()
        self._investment_profile = InvestmentProfile()
        self._password_hash: Optional[str] = None
        self._last_login_at: Optional[datetime] = None
        self._email_verified: bool = False
        self._phone_verified: bool = False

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
    def avatar_url(self) -> Optional[str]:
        return self._avatar_url

    @property
    def bio(self) -> Optional[str]:
        return self._bio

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
    def settings(self) -> UserSettings:
        return self._settings

    @property
    def investment_profile(self) -> InvestmentProfile:
        return self._investment_profile

    @property
    def password_hash(self) -> Optional[str]:
        return self._password_hash

    @property
    def last_login_at(self) -> Optional[datetime]:
        return self._last_login_at

    @property
    def email_verified(self) -> bool:
        return self._email_verified

    @property
    def phone_verified(self) -> bool:
        return self._phone_verified

    @property
    def is_child(self) -> bool:
        return self._role in [UserRole.CHILD, UserRole.TEEN]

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

    def set_password_hash(self, password_hash: str) -> None:
        """Set password hash"""
        self._password_hash = password_hash
        self.touch()

    def verify_email(self) -> None:
        """Mark email as verified"""
        self._email_verified = True
        self.touch()

    def verify_phone(self) -> None:
        """Mark phone as verified"""
        self._phone_verified = True
        self.touch()

    def record_login(self) -> None:
        """Record login timestamp"""
        self._last_login_at = datetime.utcnow()
        self.touch()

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
        self, 
        full_name: Optional[str] = None, 
        phone: Optional[PhoneNumber] = None,
        avatar_url: Optional[str] = None,
        bio: Optional[str] = None,
        date_of_birth: Optional[datetime] = None,
    ) -> None:
        """Update user profile (UC-USR-002)"""
        if full_name is not None:
            self._full_name = full_name
        if phone is not None:
            self._phone = phone
        if avatar_url is not None:
            self._avatar_url = avatar_url
        if bio is not None:
            self._bio = bio
        if date_of_birth is not None:
            self._date_of_birth = date_of_birth
        self.touch()

    def update_settings(self, settings: UserSettings) -> None:
        """Update user settings (UC-USR-003)"""
        self._settings = settings
        self.touch()

    def update_investment_profile(self, profile: InvestmentProfile) -> None:
        """Update investment profile"""
        self._investment_profile = profile
        self.touch()

    def promote_to_parent(self) -> None:
        """Promote user to parent role"""
        if self._role in [UserRole.CHILD, UserRole.TEEN]:
            raise ValueError("Cannot promote child/teen to parent")
        self._role = UserRole.PARENT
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
            "avatar_url": self._avatar_url,
            "bio": self._bio,
            "status": self._status.value,
            "broker_account_ids": self._broker_accounts,
            "group_ids": self._group_ids,
            "settings": self._settings.to_dict(),
            "investment_profile": self._investment_profile.to_dict(),
            "email_verified": self._email_verified,
            "phone_verified": self._phone_verified,
            "last_login_at": self._last_login_at.isoformat() if self._last_login_at else None,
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
            avatar_url=data.get("avatar_url"),
            bio=data.get("bio"),
        )
        user._status = AccountStatus(data.get("status", "PENDING_VERIFICATION"))
        user._broker_accounts = data.get("broker_account_ids", [])
        user._group_ids = data.get("group_ids", [])
        user._email_verified = data.get("email_verified", False)
        user._phone_verified = data.get("phone_verified", False)
        user._password_hash = data.get("password_hash")
        
        if data.get("settings"):
            user._settings = UserSettings.from_dict(data["settings"])
        if data.get("investment_profile"):
            user._investment_profile = InvestmentProfile.from_dict(data["investment_profile"])
        if data.get("last_login_at"):
            user._last_login_at = datetime.fromisoformat(data["last_login_at"])
        
        return user
