"""
API v1 router.
Aggregates all v1 API endpoints.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import auth, health

# Create API v1 router
api_router = APIRouter(prefix="/api/v1", tags=["v1"])

# Include health check endpoint
api_router.include_router(health.router, prefix="/health", tags=["health"])

# Include authentication endpoints
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])

# Future endpoints will be registered here:
# api_router.include_router(surveys.router, prefix="/surveys", tags=["surveys"])
# api_router.include_router(sites.router, prefix="/sites", tags=["sites"])
# api_router.include_router(devices.router, prefix="/devices", tags=["devices"])
# api_router.include_router(observations.router, prefix="/observations", tags=["observations"])
