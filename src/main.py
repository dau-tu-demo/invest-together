"""SmartVest API - Application entry point.

Run with:
    uvicorn src.main:app --reload --port 8000
"""

from contextlib import asynccontextmanager
from datetime import datetime, timezone
from collections.abc import AsyncGenerator

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.core.logging import setup_logging
from src.core.settings import get_settings
from src.api.exception_handlers import register_exception_handlers
from src.api.v1.router import v1_router
from src.infrastructure.database.connection import close_db_connection

logger = structlog.get_logger(__name__)


def create_app() -> FastAPI:
    """Application factory - creates and configures the FastAPI app."""
    settings = get_settings()

    # Logging first
    setup_logging()

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncGenerator[None, None]:
        logger.info(
            "application_startup",
            app=settings.app_name,
            environment=settings.environment,
        )
        yield
        logger.info("application_shutdown")
        await close_db_connection()

    application = FastAPI(
        title="SmartVest API",
        description=(
            "Non-custodial Social & Family Investing Platform.\n\n"
            "### Features\n"
            "- Multi-Broker Integration (TCBS, SSI, VNDirect)\n"
            "- Virtual Ledger for tracking group ownership\n"
            "- Group Investing with voting mechanisms\n"
            "- Family Invest for parent-child education\n"
        ),
        version="0.2.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # CORS
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Exception handlers
    register_exception_handlers(application)

    # Routers
    application.include_router(v1_router, prefix=settings.api_v1_prefix)

    # Health & admin endpoints
    @application.get("/health", tags=["Health"])
    async def health_check():
        return {
            "status": "healthy",
            "version": "0.2.0",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    @application.get("/", tags=["Health"])
    async def root():
        return {
            "name": "SmartVest API",
            "version": "0.2.0",
            "docs": "/docs",
            "health": "/health",
        }

    @application.get("/msadmin/health", tags=["Admin"])
    async def admin_health():
        return {"status": "UP", "timestamp": datetime.now(timezone.utc).isoformat()}

    @application.get("/msadmin/info", tags=["Admin"])
    async def admin_info():
        return {
            "app": settings.app_name,
            "version": "0.2.0",
            "environment": settings.environment,
            "framework": "FastAPI",
            "architecture": "Clean Architecture + SOLID",
        }

    return application


# Module-level instance for ``uvicorn src.main:app``
app = create_app()
