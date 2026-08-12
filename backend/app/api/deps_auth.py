"""
Authentication dependencies for the API layer.
Resolves the current user from a bearer token and provides
role/permission guards.
"""

from typing import Annotated, Awaitable, Callable, Optional

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import db_session
from app.core.exceptions import AuthenticationError, AuthorizationError
from app.db.models import User
from app.services.auth_service import AuthService

# Bearer token security scheme (appears in Swagger UI)
bearer_scheme = HTTPBearer(auto_error=False)


def get_auth_service(
    db: Annotated[AsyncSession, Depends(db_session)],
) -> AuthService:
    """
    Dependency providing an AuthService bound to the request's DB session.

    Args:
        db: Database session

    Returns:
        AuthService: Auth service instance
    """
    return AuthService(db)


def get_bearer_token(
    credentials: Annotated[Optional[HTTPAuthorizationCredentials], Depends(bearer_scheme)],
) -> str:
    """
    Extract the bearer token from the Authorization header.

    Args:
        credentials: Parsed Authorization header credentials

    Returns:
        str: Bearer token

    Raises:
        AuthenticationError: If no bearer token is provided
    """
    if credentials is None or not credentials.credentials:
        raise AuthenticationError(message="Not authenticated")
    return credentials.credentials


async def get_current_user(
    token: Annotated[str, Depends(get_bearer_token)],
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> User:
    """
    Resolve the current authenticated user from the access token.

    Args:
        token: Bearer access token
        auth_service: Auth service

    Returns:
        User: Authenticated user

    Raises:
        AuthenticationError: If the token is invalid, revoked, or user inactive
    """
    return await auth_service.validate_access_token(token)


async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    """
    Ensure the current user is active.

    Args:
        current_user: Authenticated user

    Returns:
        User: Active authenticated user

    Raises:
        AuthenticationError: If the account is deactivated
    """
    if not current_user.is_active:
        raise AuthenticationError(message="Account is deactivated")
    return current_user


def require_roles(*roles: str) -> Callable[..., Awaitable[User]]:
    """
    Dependency factory that restricts access to the given roles.

    Args:
        *roles: Allowed role identifiers

    Returns:
        Callable dependency that returns the user or raises AuthorizationError

    Example:
        @router.get("/admin", dependencies=[Depends(require_roles("admin"))])
    """

    async def role_checker(
        current_user: Annotated[User, Depends(get_current_active_user)],
    ) -> User:
        if current_user.role_id not in roles:
            raise AuthorizationError(message="You do not have permission to perform this action")
        return current_user

    return role_checker


def get_client_info(request: Request) -> tuple[Optional[str], Optional[str]]:
    """
    Extract client IP address and user agent from a request.

    Args:
        request: Incoming HTTP request

    Returns:
        tuple[Optional[str], Optional[str]]: (ip_address, user_agent)
    """
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    return ip_address, user_agent
