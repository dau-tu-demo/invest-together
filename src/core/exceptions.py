"""
Custom exceptions for the SmartVest platform.
"""

from typing import Optional, Dict, Any


class SmartVestException(Exception):
    """Base exception for all SmartVest errors"""

    def __init__(
        self,
        message: str,
        code: str = "SMARTVEST_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message)
        self.message = message
        self.code = code
        self.details = details or {}

    def to_dict(self) -> Dict[str, Any]:
        return {"code": self.code, "message": self.message, "details": self.details}


# ============================================================================
# BROKER EXCEPTIONS
# ============================================================================


class BrokerException(SmartVestException):
    """Base exception for broker-related errors"""

    def __init__(
        self,
        message: str,
        broker_type: str,
        code: str = "BROKER_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, code, details)
        self.broker_type = broker_type


class BrokerAuthenticationError(BrokerException):
    """Raised when broker authentication fails"""

    def __init__(self, broker_type: str, message: str = "Authentication failed"):
        super().__init__(
            message=message, broker_type=broker_type, code="BROKER_AUTH_ERROR"
        )


class BrokerConnectionError(BrokerException):
    """Raised when connection to broker fails"""

    def __init__(self, broker_type: str, message: str = "Connection failed"):
        super().__init__(
            message=message, broker_type=broker_type, code="BROKER_CONNECTION_ERROR"
        )


class BrokerOrderError(BrokerException):
    """Raised when order execution fails"""

    def __init__(
        self,
        broker_type: str,
        order_id: Optional[str] = None,
        message: str = "Order execution failed",
    ):
        super().__init__(
            message=message,
            broker_type=broker_type,
            code="BROKER_ORDER_ERROR",
            details={"order_id": order_id} if order_id else {},
        )


class InsufficientBuyingPowerError(BrokerException):
    """Raised when account has insufficient buying power"""

    def __init__(self, broker_type: str, required: float, available: float):
        super().__init__(
            message=f"Insufficient buying power. Required: {required}, Available: {available}",
            broker_type=broker_type,
            code="INSUFFICIENT_BUYING_POWER",
            details={"required": required, "available": available},
        )


# ============================================================================
# VALIDATION EXCEPTIONS
# ============================================================================


class ValidationException(SmartVestException):
    """Base exception for validation errors"""

    def __init__(
        self,
        message: str,
        field: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="VALIDATION_ERROR",
            details={**(details or {}), "field": field} if field else details,
        )
        self.field = field


class InvalidOrderError(ValidationException):
    """Raised when order parameters are invalid"""

    pass


class InvalidSymbolError(ValidationException):
    """Raised when stock symbol is invalid"""

    pass


# ============================================================================
# LEDGER EXCEPTIONS
# ============================================================================


class LedgerException(SmartVestException):
    """Base exception for virtual ledger errors"""

    def __init__(
        self,
        message: str,
        code: str = "LEDGER_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, code, details)


class InsufficientVirtualBalanceError(LedgerException):
    """Raised when virtual balance is insufficient"""

    def __init__(self, user_id: str, required: float, available: float):
        super().__init__(
            message=f"Insufficient virtual balance for user {user_id}",
            code="INSUFFICIENT_VIRTUAL_BALANCE",
            details={"user_id": user_id, "required": required, "available": available},
        )


class PositionNotFoundError(LedgerException):
    """Raised when virtual position is not found"""

    def __init__(self, user_id: str, symbol: str, group_id: str):
        super().__init__(
            message=f"Position not found for user {user_id}, symbol {symbol} in group {group_id}",
            code="POSITION_NOT_FOUND",
            details={"user_id": user_id, "symbol": symbol, "group_id": group_id},
        )


# ============================================================================
# GROUP/AUTHORIZATION EXCEPTIONS
# ============================================================================


class AuthorizationException(SmartVestException):
    """Base exception for authorization errors"""

    def __init__(
        self,
        message: str,
        code: str = "AUTHORIZATION_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, code, details)


class GroupAccessDeniedError(AuthorizationException):
    """Raised when user doesn't have access to a group"""

    def __init__(self, user_id: str, group_id: str):
        super().__init__(
            message=f"User {user_id} does not have access to group {group_id}",
            code="GROUP_ACCESS_DENIED",
            details={"user_id": user_id, "group_id": group_id},
        )


class NotGroupOwnerError(AuthorizationException):
    """Raised when action requires group owner permission"""

    def __init__(self, user_id: str, group_id: str):
        super().__init__(
            message=f"User {user_id} is not the owner of group {group_id}",
            code="NOT_GROUP_OWNER",
            details={"user_id": user_id, "group_id": group_id},
        )
