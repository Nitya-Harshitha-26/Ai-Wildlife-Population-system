"""
MongoDB connection management.
Provides async MongoDB client with dependency injection support.
"""

from typing import AsyncGenerator
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


# MongoDB client
mongodb_client: AsyncIOMotorClient | None = None


def get_mongodb_client() -> AsyncIOMotorClient:
    """
    Get MongoDB client instance.
    
    Returns:
        AsyncIOMotorClient: MongoDB client
        
    Raises:
        RuntimeError: If client is not initialized
    """
    if mongodb_client is None:
        raise RuntimeError("MongoDB client not initialized")
    return mongodb_client


async def get_mongodb_session() -> AsyncGenerator[AsyncIOMotorClient, None]:
    """
    Dependency injection for MongoDB client.
    
    Yields:
        AsyncIOMotorClient: MongoDB client
        
    Example:
        @app.get("/telemetry")
        async def get_telemetry(mongo: AsyncIOMotorClient = Depends(get_mongodb_session)):
            collection = mongo.wildlife_intelligence.device_telemetry
            cursor = collection.find().sort("timestamp", -1).limit(100)
            return await cursor.to_list(length=100)
    """
    client = get_mongodb_client()
    try:
        yield client
    except Exception as e:
        logger.error(f"MongoDB session error: {e}")
        raise


async def init_mongodb() -> None:
    """
    Initialize MongoDB connection.
    Test connection and log success/failure.
    """
    global mongodb_client
    
    try:
        mongodb_client = AsyncIOMotorClient(settings.mongodb_url)
        # Test connection
        await mongodb_client.admin.command('ping')
        logger.info("MongoDB connection established successfully")
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        raise


async def close_mongodb() -> None:
    """
    Close MongoDB connection.
    """
    global mongodb_client
    
    if mongodb_client:
        try:
            mongodb_client.close()
            logger.info("MongoDB connection closed successfully")
        except Exception as e:
            logger.error(f"Error closing MongoDB connection: {e}")
        finally:
            mongodb_client = None
