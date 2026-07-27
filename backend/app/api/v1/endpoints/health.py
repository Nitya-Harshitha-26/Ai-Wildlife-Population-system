"""
Health check endpoint.
Provides system health status for monitoring and load balancers.
"""

from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as redis
from motor.motor_asyncio import AsyncIOMotorClient

from app.api.deps import db_session, mongodb_session, redis_session
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.get("/")
async def health_check(
    db: AsyncSession = Depends(db_session),
    mongo: AsyncIOMotorClient = Depends(mongodb_session),
    redis_client: redis.Redis = Depends(redis_session),
) -> dict:
    """
    Health check endpoint.
    Returns the health status of all system components.
    
    Returns:
        dict: Health status including database, MongoDB, Redis status
    """
    health_status = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": settings.app_version,
        "environment": settings.environment,
        "components": {
            "database": "unknown",
            "mongodb": "unknown",
            "redis": "unknown",
        },
    }
    
    # Check PostgreSQL
    try:
        await db.execute("SELECT 1")
        health_status["components"]["database"] = "healthy"
    except Exception as e:
        logger.error(f"Health check - Database error: {e}")
        health_status["components"]["database"] = "unhealthy"
        health_status["status"] = "degraded"
    
    # Check MongoDB
    try:
        await mongo.admin.command('ping')
        health_status["components"]["mongodb"] = "healthy"
    except Exception as e:
        logger.error(f"Health check - MongoDB error: {e}")
        health_status["components"]["mongodb"] = "unhealthy"
        health_status["status"] = "degraded"
    
    # Check Redis
    try:
        await redis_client.ping()
        health_status["components"]["redis"] = "healthy"
    except Exception as e:
        logger.error(f"Health check - Redis error: {e}")
        health_status["components"]["redis"] = "unhealthy"
        health_status["status"] = "degraded"
    
    # Set overall status
    if all(status == "healthy" for status in health_status["components"].values()):
        health_status["status"] = "healthy"
    else:
        health_status["status"] = "degraded"
    
    return health_status


@router.get("/readiness")
async def readiness_check() -> dict:
    """
    Readiness check endpoint.
    Returns whether the application is ready to accept traffic.
    
    Returns:
        dict: Readiness status
    """
    return {
        "status": "ready",
        "timestamp": datetime.utcnow().isoformat(),
    }


@router.get("/liveness")
async def liveness_check() -> dict:
    """
    Liveness check endpoint.
    Returns whether the application is running.
    
    Returns:
        dict: Liveness status
    """
    return {
        "status": "alive",
        "timestamp": datetime.utcnow().isoformat(),
    }
