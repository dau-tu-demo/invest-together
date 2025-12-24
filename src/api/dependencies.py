"""
Dependency Injection Container.
Provides dependencies for FastAPI endpoints.
Following Dependency Inversion Principle (DIP) - SOLID
"""

import os
from functools import lru_cache
from typing import Generator

# Repositories
from src.infrastructure.repositories import (
    InMemoryUserRepository,
    InMemoryBrokerAccountRepository,
    InMemoryGroupRepository,
    InMemoryVirtualLedgerRepository,
)

# Infrastructure
from src.infrastructure.cache import InMemoryCacheService

# Services
from src.services.user_service import UserService
from src.services.broker_service import BrokerIntegrationService
from src.services.group_service import GroupService
from src.services.ledger_service import VirtualLedgerService


# Check if we should use PostgreSQL (for production with Supabase)
USE_POSTGRES = os.getenv("USE_POSTGRES", "false").lower() == "true"


class Container:
    """
    Simple DI Container.
    Manages singleton instances of repositories and services.
    
    Supports both:
    - InMemory repositories (for demo/testing)
    - PostgreSQL repositories (for production with Supabase)
    """

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        """Initialize all dependencies"""
        global USE_POSTGRES
        
        if USE_POSTGRES:
            self._init_postgres()
        else:
            self._init_inmemory()

        # Infrastructure (same for both modes)
        self._cache_service = InMemoryCacheService()

        # Services
        self._user_service = UserService(self._user_repo)
        self._broker_service = BrokerIntegrationService(
            self._broker_account_repo, self._cache_service
        )
        self._group_service = GroupService(self._group_repo, self._user_repo)
        self._ledger_service = VirtualLedgerService(self._ledger_repo, self._group_repo)

    def _init_inmemory(self):
        """Initialize in-memory repositories (for demo)"""
        self._user_repo = InMemoryUserRepository()
        self._broker_account_repo = InMemoryBrokerAccountRepository()
        self._group_repo = InMemoryGroupRepository()
        self._ledger_repo = InMemoryVirtualLedgerRepository()

    def _init_postgres(self):
        """Initialize PostgreSQL repositories (for production)"""
        # Import here to avoid loading asyncpg if not needed
        from src.infrastructure.database import DatabasePool
        from src.infrastructure.postgres_repositories import PostgresUserRepository
        
        # Note: Database pool must be initialized before use
        # This will be done in app startup event
        self._db_pool = DatabasePool()
        self._user_repo = PostgresUserRepository(self._db_pool)
        
        # For now, keep these as InMemory until we create Postgres versions
        self._broker_account_repo = InMemoryBrokerAccountRepository()
        self._group_repo = InMemoryGroupRepository()
        self._ledger_repo = InMemoryVirtualLedgerRepository()

    @property
    def user_repository(self) -> InMemoryUserRepository:
        return self._user_repo

    @property
    def broker_account_repository(self) -> InMemoryBrokerAccountRepository:
        return self._broker_account_repo

    @property
    def group_repository(self) -> InMemoryGroupRepository:
        return self._group_repo

    @property
    def ledger_repository(self) -> InMemoryVirtualLedgerRepository:
        return self._ledger_repo

    @property
    def cache_service(self) -> InMemoryCacheService:
        return self._cache_service

    @property
    def user_service(self) -> UserService:
        return self._user_service

    @property
    def broker_service(self) -> BrokerIntegrationService:
        return self._broker_service

    @property
    def group_service(self) -> GroupService:
        return self._group_service

    @property
    def ledger_service(self) -> VirtualLedgerService:
        return self._ledger_service


# Singleton container instance
@lru_cache()
def get_container() -> Container:
    """Get the singleton container instance"""
    return Container()


# FastAPI Dependency functions
def get_user_service() -> UserService:
    """FastAPI dependency for UserService"""
    return get_container().user_service


def get_broker_service() -> BrokerIntegrationService:
    """FastAPI dependency for BrokerIntegrationService"""
    return get_container().broker_service


def get_group_service() -> GroupService:
    """FastAPI dependency for GroupService"""
    return get_container().group_service


def get_ledger_service() -> VirtualLedgerService:
    """FastAPI dependency for VirtualLedgerService"""
    return get_container().ledger_service


def get_cache_service() -> InMemoryCacheService:
    """FastAPI dependency for CacheService"""
    return get_container().cache_service
