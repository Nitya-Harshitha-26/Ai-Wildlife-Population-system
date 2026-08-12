"""
Redis connection management.
Provides Redis client with dependency injection support.
"""

from typing import AsyncGenerator
import redis.asyncio as redis
from redis.asyncio import ConnectionPool

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


# Redis connection pool
redis_pool: ConnectionPool | None = None


def get_redis_pool() -> ConnectionPool:
    """
    Get Redis connection pool instance.
    
    Returns:
        ConnectionPool: Redis connection pool
        
    Raises:
        RuntimeError: If pool is not initialized
    """
    if redis_pool is None:
        raise RuntimeError("Redis pool not initialized")
    return redis_pool


def get_redis_client() -> redis.Redis:
    """
    Get a Redis client backed by the global connection pool.
    
    Returns:
        redis.Redis: Redis client
        
    Raises:
        RuntimeError: If pool is not initialized
    """
    return redis.Redis(connection_pool=get_redis_pool())


async def get_redis_session() -> AsyncGenerator[redis.Redis, None]:
    """
    Dependency injection for Redis client.
    
    Yields:
        redis.Redis: Redis client
        
    Example:
        @app.get("/cache")
        async def get_cache(redis_client: redis.Redis = Depends(get_redis_session)):
            value = await redis_client.get("key")
            return {"value": value}
    """
    pool = get_redis_pool()
    client = redis.Redis(connection_pool=pool)
    try:
        yield client
    except Exception as e:
        logger.error(f"Redis session error: {e}")
        raise
    finally:
        await client.close()


async def init_redis() -> None:
    """
    Initialize Redis connection.
    Test connection and log success/failure.
    """
    global redis_pool
    
    try:
        redis_pool = ConnectionPool.from_url(
            settings.redis_url,
            max_connections=settings.redis_max_connections,
            socket_timeout=settings.redis_socket_timeout,
            socket_connect_timeout=settings.redis_socket_connect_timeout,
            decode_responses=True,
        )
        
        # Test connection
        client = redis.Redis(connection_pool=redis_pool)
        await client.ping()
        await client.close()
        
        logger.info("Redis connection established successfully")
    except Exception as e:
        logger.error(f"Failed to connect to Redis: {e}")
        raise


async def close_redis() -> None:
    """
    Close Redis connection pool.
    """
    global redis_pool
    
    if redis_pool:
        try:
            await redis_pool.disconnect()
            logger.info("Redis connection closed successfully")
        except Exception as e:
            logger.error(f"Error closing Redis connection: {e}")
        finally:
            redis_pool = None
