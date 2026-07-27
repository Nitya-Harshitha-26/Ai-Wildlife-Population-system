"""
Dependency injection for API layer.
Centralizes all FastAPI dependencies.
"""

from typing import AsyncGenerator
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as redis
from motor.motor_asyncio import AsyncIOMotorClient

from app.db.session import get_db_session
from app.db.mongodb import get_mongodb_session
from app.db.redis import get_redis_session


# Database dependencies
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for PostgreSQL database session."""
    async for session in get_db_session():
        yield session


async def mongodb_session() -> AsyncGenerator[AsyncIOMotorClient, None]:
    """Dependency for MongoDB client."""
    async for client in get_mongodb_session():
        yield client


async def redis_session() -> AsyncGenerator[redis.Redis, None]:
    """Dependency for Redis client."""
    async for client in get_redis_session():
        yield client


# Convenience exports
DependsDB = Depends(db_session)
DependsMongo = Depends(mongodb_session)
DependsRedis = Depends(redis_session)
