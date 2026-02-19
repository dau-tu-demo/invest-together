"""FastAPI exception handlers - maps domain exceptions to HTTP responses."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

import structlog

from src.core.exceptions import (
    ApplicationException,
    AuthorizationException,
    BrokerAuthenticationError,
    BrokerConnectionError,
    BrokerException,
    BrokerOrderError,
    DomainException,
    DuplicateEntityException,
    EntityNotFoundException,
    InfrastructureException,
    InsufficientBuyingPowerError,
    InsufficientVirtualBalanceError,
    InvalidEntityStateException,
    PositionNotFoundError,
    SmartVestException,
    ValidationException,
)

logger = structlog.get_logger(__name__)


def _error_body(status: int, message: str, details: dict | None = None) -> dict:
    """Standard error response body."""
    body: dict = {"status": status, "error": message}
    if details:
        body["details"] = details
    return body


def register_exception_handlers(app: FastAPI) -> None:
    """Register all exception handlers on the FastAPI app."""

    # --- 404 ---
    @app.exception_handler(EntityNotFoundException)
    async def entity_not_found_handler(request: Request, exc: EntityNotFoundException) -> JSONResponse:
        return JSONResponse(
            status_code=404,
            content=_error_body(404, exc.message, exc.details),
        )

    # --- 409 ---
    @app.exception_handler(DuplicateEntityException)
    async def duplicate_entity_handler(request: Request, exc: DuplicateEntityException) -> JSONResponse:
        return JSONResponse(
            status_code=409,
            content=_error_body(409, exc.message, exc.details),
        )

    # --- 422 ---
    @app.exception_handler(ValidationException)
    async def validation_handler(request: Request, exc: ValidationException) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content=_error_body(422, exc.message, exc.details),
        )

    # --- 400 ---
    @app.exception_handler(InvalidEntityStateException)
    async def invalid_state_handler(request: Request, exc: InvalidEntityStateException) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content=_error_body(400, exc.message, exc.details),
        )

    @app.exception_handler(InsufficientVirtualBalanceError)
    async def balance_handler(request: Request, exc: InsufficientVirtualBalanceError) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content=_error_body(400, exc.message, exc.details),
        )

    @app.exception_handler(PositionNotFoundError)
    async def position_handler(request: Request, exc: PositionNotFoundError) -> JSONResponse:
        return JSONResponse(
            status_code=404,
            content=_error_body(404, exc.message, exc.details),
        )

    # --- 403 ---
    @app.exception_handler(AuthorizationException)
    async def authorization_handler(request: Request, exc: AuthorizationException) -> JSONResponse:
        return JSONResponse(
            status_code=403,
            content=_error_body(403, exc.message, exc.details),
        )

    # --- Broker errors ---
    @app.exception_handler(InsufficientBuyingPowerError)
    async def buying_power_handler(request: Request, exc: InsufficientBuyingPowerError) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content=_error_body(400, exc.message, exc.details),
        )

    @app.exception_handler(BrokerAuthenticationError)
    async def broker_auth_handler(request: Request, exc: BrokerAuthenticationError) -> JSONResponse:
        return JSONResponse(
            status_code=401,
            content=_error_body(401, exc.message, exc.details),
        )

    @app.exception_handler(BrokerConnectionError)
    async def broker_conn_handler(request: Request, exc: BrokerConnectionError) -> JSONResponse:
        return JSONResponse(
            status_code=502,
            content=_error_body(502, exc.message, exc.details),
        )

    @app.exception_handler(BrokerOrderError)
    async def broker_order_handler(request: Request, exc: BrokerOrderError) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content=_error_body(400, exc.message, exc.details),
        )

    # --- Catch-all for remaining domain/app/infra ---
    @app.exception_handler(DomainException)
    async def domain_handler(request: Request, exc: DomainException) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content=_error_body(400, exc.message, exc.details),
        )

    @app.exception_handler(ApplicationException)
    async def app_handler(request: Request, exc: ApplicationException) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content=_error_body(400, exc.message, exc.details),
        )

    @app.exception_handler(InfrastructureException)
    async def infra_handler(request: Request, exc: InfrastructureException) -> JSONResponse:
        logger.error("infrastructure_error", error=exc.message, details=exc.details)
        return JSONResponse(
            status_code=500,
            content=_error_body(500, "Internal infrastructure error"),
        )

    # --- Global fallback ---
    @app.exception_handler(Exception)
    async def global_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("unhandled_error", error=str(exc))
        return JSONResponse(
            status_code=500,
            content=_error_body(500, "Internal server error"),
        )
