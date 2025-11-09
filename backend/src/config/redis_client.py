"""
Redis client configuration and connection management.
"""

import redis
from redis.connection import ConnectionPool
from typing import Optional
from loguru import logger

from .settings import settings


class RedisClient:
    """Redis client wrapper for connection management."""

    def __init__(self):
        self.pool: Optional[ConnectionPool] = None
        self.client: Optional[redis.Redis] = None

    def connect(self):
        """Initialize Redis connection pool and client."""
        try:
            logger.info(f"Connecting to Redis: {settings.redis_url}")

            self.pool = ConnectionPool.from_url(
                settings.redis_url,
                max_connections=settings.redis_max_connections,
                decode_responses=True,  # Automatically decode responses to strings
            )

            self.client = redis.Redis(connection_pool=self.pool)

            # Test connection
            self.client.ping()
            logger.info("Redis connection established successfully")

        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise

    def disconnect(self):
        """Close Redis connection."""
        try:
            if self.client:
                self.client.close()
            if self.pool:
                self.pool.disconnect()
            logger.info("Redis connection closed")
        except Exception as e:
            logger.error(f"Error closing Redis connection: {e}")

    def get_client(self) -> redis.Redis:
        """Get Redis client instance."""
        if not self.client:
            raise RuntimeError("Redis client not initialized. Call connect() first.")
        return self.client

    async def set_with_expiry(self, key: str, value: str, expiry_seconds: int):
        """Set a key with expiration time."""
        try:
            self.client.setex(key, expiry_seconds, value)
        except Exception as e:
            logger.error(f"Error setting Redis key {key}: {e}")
            raise

    async def get(self, key: str) -> Optional[str]:
        """Get value by key."""
        try:
            return self.client.get(key)
        except Exception as e:
            logger.error(f"Error getting Redis key {key}: {e}")
            return None

    async def delete(self, key: str):
        """Delete a key."""
        try:
            self.client.delete(key)
        except Exception as e:
            logger.error(f"Error deleting Redis key {key}: {e}")
            raise

    async def increment(self, key: str, amount: int = 1) -> int:
        """Increment a counter."""
        try:
            return self.client.incrby(key, amount)
        except Exception as e:
            logger.error(f"Error incrementing Redis key {key}: {e}")
            raise

    async def exists(self, key: str) -> bool:
        """Check if key exists."""
        try:
            return bool(self.client.exists(key))
        except Exception as e:
            logger.error(f"Error checking Redis key {key}: {e}")
            return False


# Global Redis client instance
redis_client = RedisClient()


def get_redis() -> RedisClient:
    """Dependency to get Redis client."""
    return redis_client
