"""
Base classes and common utilities for the SmartVest platform.
"""

from abc import ABC, abstractmethod
from typing import TypeVar, Generic, Optional, List
from datetime import datetime
from uuid import uuid4
import hashlib


T = TypeVar("T")


class Entity(ABC):
    """
    Base class for all domain entities.
    Entities have identity and lifecycle.
    """

    def __init__(self, id: Optional[str] = None):
        self._id = id or str(uuid4())
        self._created_at = datetime.utcnow()
        self._updated_at = datetime.utcnow()

    @property
    def id(self) -> str:
        return self._id

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def updated_at(self) -> datetime:
        return self._updated_at

    def touch(self) -> None:
        """Update the updated_at timestamp"""
        self._updated_at = datetime.utcnow()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Entity):
            return False
        return self._id == other._id

    def __hash__(self) -> int:
        return hash(self._id)


class ValueObject(ABC):
    """
    Base class for value objects.
    Value objects are immutable and compared by value.
    """

    @abstractmethod
    def __eq__(self, other: object) -> bool:
        pass

    @abstractmethod
    def __hash__(self) -> int:
        pass


class AggregateRoot(Entity):
    """
    Base class for aggregate roots.
    Aggregate roots are the entry point for accessing aggregates.
    """

    def __init__(self, id: Optional[str] = None):
        super().__init__(id)
        self._domain_events: List["DomainEvent"] = []

    def add_domain_event(self, event: "DomainEvent") -> None:
        """Add a domain event to be published"""
        self._domain_events.append(event)

    def clear_domain_events(self) -> List["DomainEvent"]:
        """Clear and return all domain events"""
        events = self._domain_events.copy()
        self._domain_events.clear()
        return events

    @property
    def domain_events(self) -> List["DomainEvent"]:
        return self._domain_events.copy()


class DomainEvent:
    """Base class for domain events"""

    def __init__(self, aggregate_id: str, event_type: str):
        self.event_id = str(uuid4())
        self.aggregate_id = aggregate_id
        self.event_type = event_type
        self.occurred_at = datetime.utcnow()

    def to_dict(self) -> dict:
        return {
            "event_id": self.event_id,
            "aggregate_id": self.aggregate_id,
            "event_type": self.event_type,
            "occurred_at": self.occurred_at.isoformat(),
        }


class Result(Generic[T]):
    """
    Result monad for handling success/failure without exceptions.
    Follows Railway Oriented Programming pattern.
    """

    def __init__(
        self, success: bool, value: Optional[T] = None, error: Optional[str] = None
    ):
        self._success = success
        self._value = value
        self._error = error

    @classmethod
    def ok(cls, value: T) -> "Result[T]":
        """Create a success result"""
        return cls(success=True, value=value)

    @classmethod
    def fail(cls, error: str) -> "Result[T]":
        """Create a failure result"""
        return cls(success=False, error=error)

    @property
    def is_success(self) -> bool:
        return self._success

    @property
    def is_failure(self) -> bool:
        return not self._success

    @property
    def value(self) -> T:
        if not self._success:
            raise ValueError(f"Cannot get value from failed result: {self._error}")
        return self._value  # type: ignore

    @property
    def error(self) -> str:
        if self._success:
            raise ValueError("Cannot get error from successful result")
        return self._error  # type: ignore

    def __repr__(self) -> str:
        if self._success:
            return f"Result.ok({self._value})"
        return f"Result.fail({self._error})"


class DataMasker:
    """
    Utility for masking sensitive data.
    Implements Zero-Knowledge Architecture requirement from PRD.
    """

    @staticmethod
    def mask_email(email: str) -> str:
        """Mask email for logging/analytics"""
        if "@" not in email:
            return "***"
        local, domain = email.split("@", 1)
        if len(local) <= 2:
            return f"**@{domain}"
        return f"{local[0]}***{local[-1]}@{domain}"

    @staticmethod
    def mask_phone(phone: str) -> str:
        """Mask phone number"""
        if len(phone) < 4:
            return "***"
        return f"***{phone[-4:]}"

    @staticmethod
    def mask_account_id(account_id: str) -> str:
        """Mask broker account ID"""
        if len(account_id) < 4:
            return "***"
        return f"{account_id[:2]}***{account_id[-2:]}"

    @staticmethod
    def hash_for_analytics(value: str, salt: str = "") -> str:
        """Create one-way hash for anonymous analytics"""
        return hashlib.sha256(f"{salt}{value}".encode()).hexdigest()[:16]
