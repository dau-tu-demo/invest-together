"""Custom exceptions for the SmartVest platform.

Layered exception hierarchy following Clean Architecture:
- SmartVestException (base)
  - DomainException (business rule violations)
  - ApplicationException (service/use-case errors)
  - InfrastructureException (external system failures)
"""

from typing import Any


# ============================================================================
# BASE EXCEPTION
# ============================================================================


class SmartVestException(Exception):
    """Base exception for all SmartVest errors."""

    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        self.message = message
        self.details = details or {}
        super().__init__(message)


# ============================================================================
# LAYER EXCEPTIONS
# ============================================================================


class DomainException(SmartVestException):
    """Base exception for domain layer errors (business rules)."""

    pass


class ApplicationException(SmartVestException):
    """Base exception for application layer errors (use cases)."""

    pass


class InfrastructureException(SmartVestException):
    """Base exception for infrastructure layer errors (external systems)."""

    pass


# ============================================================================
# DOMAIN EXCEPTIONS
# ============================================================================


class EntityNotFoundException(DomainException):
    """Raised when an entity is not found."""

    def __init__(self, entity_type: str, entity_id: str) -> None:
        super().__init__(
            message=f"{entity_type} with id '{entity_id}' not found",
            details={"entity_type": entity_type, "entity_id": entity_id},
        )


class DuplicateEntityException(DomainException):
    """Raised when attempting to create a duplicate entity."""

    def __init__(self, entity_type: str, field: str, value: str) -> None:
        super().__init__(
            message=f"{entity_type} with {field} '{value}' already exists",
            details={"entity_type": entity_type, "field": field, "value": value},
        )


class ValidationException(DomainException):
    """Raised when validation fails."""

    pass


class InvalidEntityStateException(DomainException):
    """Raised when entity is in invalid state for operation."""

    pass


# ============================================================================
# APPLICATION EXCEPTIONS
# ============================================================================


class ServiceException(ApplicationException):
    """Raised when service execution fails."""

    pass


class AuthorizationException(ApplicationException):
    """Raised when authorization fails."""

    pass


class GroupAccessDeniedError(AuthorizationException):
    """Raised when user doesn't have access to a group."""

    def __init__(self, user_id: str, group_id: str) -> None:
        super().__init__(
            message=f"User {user_id} does not have access to group {group_id}",
            details={"user_id": user_id, "group_id": group_id},
        )


class NotGroupOwnerError(AuthorizationException):
    """Raised when action requires group owner permission."""

    def __init__(self, user_id: str, group_id: str) -> None:
        super().__init__(
            message=f"User {user_id} is not the owner of group {group_id}",
            details={"user_id": user_id, "group_id": group_id},
        )


# ============================================================================
# INFRASTRUCTURE EXCEPTIONS
# ============================================================================


class DatabaseException(InfrastructureException):
    """Raised when database operation fails."""

    pass


class BrokerException(InfrastructureException):
    """Base exception for broker-related errors."""

    def __init__(
        self,
        message: str,
        broker_type: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message=message, details={**(details or {}), "broker_type": broker_type})
        self.broker_type = broker_type


class BrokerAuthenticationError(BrokerException):
    """Raised when broker authentication fails."""

    def __init__(self, broker_type: str, message: str = "Authentication failed") -> None:
        super().__init__(message=message, broker_type=broker_type)


class BrokerConnectionError(BrokerException):
    """Raised when connection to broker fails."""

    def __init__(self, broker_type: str, message: str = "Connection failed") -> None:
        super().__init__(message=message, broker_type=broker_type)


class BrokerOrderError(BrokerException):
    """Raised when order execution fails."""

    def __init__(
        self,
        broker_type: str,
        order_id: str | None = None,
        message: str = "Order execution failed",
    ) -> None:
        super().__init__(
            message=message,
            broker_type=broker_type,
            details={"order_id": order_id} if order_id else None,
        )


class InsufficientBuyingPowerError(BrokerException):
    """Raised when account has insufficient buying power."""

    def __init__(self, broker_type: str, required: float, available: float) -> None:
        super().__init__(
            message=f"Insufficient buying power. Required: {required}, Available: {available}",
            broker_type=broker_type,
            details={"required": required, "available": available},
        )


# ============================================================================
# LEDGER-SPECIFIC DOMAIN EXCEPTIONS
# ============================================================================


class InsufficientVirtualBalanceError(DomainException):
    """Raised when virtual balance is insufficient."""

    def __init__(self, user_id: str, required: float, available: float) -> None:
        super().__init__(
            message=f"Insufficient virtual balance for user {user_id}",
            details={"user_id": user_id, "required": required, "available": available},
        )


class PositionNotFoundError(DomainException):
    """Raised when virtual position is not found."""

    def __init__(self, user_id: str, symbol: str, group_id: str) -> None:
        super().__init__(
            message=f"Position not found for user {user_id}, symbol {symbol} in group {group_id}",
            details={"user_id": user_id, "symbol": symbol, "group_id": group_id},
        )
