"""V1 API router - aggregates all v1 route modules."""

from fastapi import APIRouter

from src.api.v1.routes import users, groups, brokers, ledger

v1_router = APIRouter()

v1_router.include_router(users.router)
v1_router.include_router(groups.router)
v1_router.include_router(brokers.router)
v1_router.include_router(ledger.router)
