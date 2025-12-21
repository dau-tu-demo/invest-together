"""
FastAPI Application Entry Point
SmartVest - Invest Together Platform
"""

from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src import __version__
from src.api.schemas import ApiResponse, HealthResponse
from src.api.routes import users, brokers, groups, ledger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    print(f"🚀 SmartVest API v{__version__} starting...")
    print("📊 Non-custodial Social & Family Investing Platform")
    print("=" * 50)
    yield
    # Shutdown
    print("👋 SmartVest API shutting down...")


# Create FastAPI application
app = FastAPI(
    title="SmartVest API",
    description="""
    ## SmartVest - Invest Together Platform
    
    Non-custodial Social & Family Investing Platform.
    
    ### Features:
    - **Multi-Broker Integration**: Connect to TCBS, SSI, VNDirect
    - **Virtual Ledger**: Track ownership within groups
    - **Group Investing**: Vote and invest together
    - **Family Invest**: Parent-child investment education
    
    ### Key Concepts:
    - **Non-custodial**: Your money stays in your broker account
    - **Virtual Ownership**: Track who owns what within a group
    - **Smart Allocation**: Split orders by amount or percentage
    """,
    version=__version__,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle all unhandled exceptions"""
    return JSONResponse(
        status_code=500,
        content=ApiResponse.error(
            message=f"Internal server error: {str(exc)}"
        ).model_dump()
    )


# Health check endpoints
@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        version=__version__,
        timestamp=datetime.utcnow()
    )


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint"""
    return {
        "name": "SmartVest API",
        "version": __version__,
        "description": "Non-custodial Social & Family Investing Platform",
        "docs": "/docs",
        "health": "/health"
    }


# Include routers
app.include_router(users.router, prefix="/api/v1")
app.include_router(brokers.router, prefix="/api/v1")
app.include_router(groups.router, prefix="/api/v1")
app.include_router(ledger.router, prefix="/api/v1")


# Admin endpoints (similar to SeABank framework)
@app.get("/msadmin/health", tags=["Admin"])
async def admin_health():
    """Admin health check"""
    return {"status": "UP", "timestamp": datetime.utcnow().isoformat()}


@app.get("/msadmin/info", tags=["Admin"])
async def admin_info():
    """Application info"""
    return {
        "app": "SmartVest",
        "version": __version__,
        "framework": "FastAPI",
        "python": "3.10+",
        "architecture": "Clean Architecture + SOLID"
    }
