"""
Database connection configuration for Supabase PostgreSQL.
"""

import os
from typing import Optional
from contextlib import asynccontextmanager
import asyncpg
from asyncpg import Pool


class DatabaseConfig:
    """Database configuration from environment variables"""
    
    def __init__(self):
        self.host = os.getenv("DB_HOST", "db.zfbbjshxduimnovfxwlt.supabase.co")
        self.port = int(os.getenv("DB_PORT", "5432"))
        self.database = os.getenv("DB_NAME", "postgres")
        self.user = os.getenv("DB_USER", "postgres")
        self.password = os.getenv("DB_PASSWORD", "")
        self.ssl = os.getenv("DB_SSL", "require")
    
    @property
    def dsn(self) -> str:
        """Get database connection string"""
        return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}"


class DatabasePool:
    """
    Singleton database connection pool manager.
    Uses asyncpg for async PostgreSQL connections.
    """
    
    _instance: Optional["DatabasePool"] = None
    _pool: Optional[Pool] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    async def initialize(self, config: Optional[DatabaseConfig] = None) -> None:
        """Initialize the connection pool"""
        if self._pool is not None:
            return
        
        config = config or DatabaseConfig()
        
        self._pool = await asyncpg.create_pool(
            host=config.host,
            port=config.port,
            database=config.database,
            user=config.user,
            password=config.password,
            ssl=config.ssl,
            min_size=2,
            max_size=10,
            command_timeout=60,
        )
    
    async def close(self) -> None:
        """Close the connection pool"""
        if self._pool is not None:
            await self._pool.close()
            self._pool = None
    
    @property
    def pool(self) -> Pool:
        """Get the connection pool"""
        if self._pool is None:
            raise RuntimeError("Database pool not initialized. Call initialize() first.")
        return self._pool
    
    @asynccontextmanager
    async def acquire(self):
        """Acquire a connection from the pool"""
        async with self.pool.acquire() as connection:
            yield connection
    
    @asynccontextmanager
    async def transaction(self):
        """Get a connection with transaction"""
        async with self.pool.acquire() as connection:
            async with connection.transaction():
                yield connection


# Global instance
db_pool = DatabasePool()


async def get_db_pool() -> DatabasePool:
    """Get the database pool instance"""
    return db_pool
