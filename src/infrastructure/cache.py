"""
Cache service implementation using in-memory storage.
For production, replace with Redis implementation.
"""

from typing import Optional, Any, Dict
from datetime import datetime, timedelta
import asyncio
import json


class InMemoryCacheService:
    """
    In-memory cache implementation.
    For demo/testing purposes. Replace with Redis for production.
    """

    def __init__(self):
        self._cache: Dict[str, tuple[Any, datetime]] = {}  # key -> (value, expires_at)
        self._lock = asyncio.Lock()

    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if key not in self._cache:
            return None

        value, expires_at = self._cache[key]
        if datetime.utcnow() > expires_at:
            # Expired
            async with self._lock:
                self._cache.pop(key, None)
            return None

        return value

    async def set(self, key: str, value: Any, ttl_seconds: int = 300) -> bool:
        """Set value in cache with TTL"""
        async with self._lock:
            expires_at = datetime.utcnow() + timedelta(seconds=ttl_seconds)
            self._cache[key] = (value, expires_at)
        return True

    async def delete(self, key: str) -> bool:
        """Delete key from cache"""
        async with self._lock:
            if key in self._cache:
                del self._cache[key]
                return True
        return False

    async def exists(self, key: str) -> bool:
        """Check if key exists and is not expired"""
        value = await self.get(key)
        return value is not None

    async def clear(self) -> None:
        """Clear all cache entries"""
        async with self._lock:
            self._cache.clear()

    async def cleanup_expired(self) -> int:
        """Remove expired entries, return count of removed"""
        now = datetime.utcnow()
        removed = 0

        async with self._lock:
            expired_keys = [
                key for key, (_, expires_at) in self._cache.items() if now > expires_at
            ]
            for key in expired_keys:
                del self._cache[key]
                removed += 1

        return removed


class CacheKeyBuilder:
    """Helper class for building consistent cache keys"""

    PREFIX = "smartvest"

    @classmethod
    def user(cls, user_id: str) -> str:
        return f"{cls.PREFIX}:user:{user_id}"

    @classmethod
    def broker_account(cls, account_id: str) -> str:
        return f"{cls.PREFIX}:broker_account:{account_id}"

    @classmethod
    def group(cls, group_id: str) -> str:
        return f"{cls.PREFIX}:group:{group_id}"

    @classmethod
    def quote(cls, symbol: str) -> str:
        return f"{cls.PREFIX}:quote:{symbol}"

    @classmethod
    def buying_power(cls, account_id: str) -> str:
        return f"{cls.PREFIX}:buying_power:{account_id}"

    @classmethod
    def portfolio(cls, account_id: str) -> str:
        return f"{cls.PREFIX}:portfolio:{account_id}"
