"""
Authentication endpoints.
Register, login, token refresh, logout, and current user.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from app.api.deps_auth import (
    get_auth_service,
    get_bearer_token,
    get_client_info,
    get_current_active_user,
)
from app.core.config import settings
from app.core.logging import get_logger
from app.db.models import User
from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    LogoutRequest,
    MessageResponse,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from app.services.auth_service import AuthService

logger = get_logger(__name__)

router = APIRouter()


def _token_response(access_token: str, refresh_token: str) -> TokenResponse:
    """Build a TokenResponse from a token pair."""
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.jwt_access_token_expire_minutes * 60,
    )


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
async def register(
    payload: RegisterRequest,
    request: Request,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> UserResponse:
    """
    Register a new user account.

    - Validates password strength (min 8 chars, upper, lower, digit, special)
    - Rejects duplicate emails
    - Defaults to the researcher role
    """
    ip_address, user_agent = get_client_info(request)
    user = await auth_service.register(
        email=payload.email,
        password=payload.password,
        first_name=payload.first_name,
        last_name=payload.last_name,
        role_id=payload.role_id.value,
        organization=payload.organization,
        phone=payload.phone,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    return UserResponse.model_validate(user)


@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Log in with email and password",
)
async def login(
    payload: LoginRequest,
    request: Request,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> LoginResponse:
    """
    Authenticate a user and return an access/refresh token pair.

    Accounts are temporarily locked after repeated failed attempts.
    """
    ip_address, user_agent = get_client_info(request)
    user, access_token, refresh_token = await auth_service.login(
        email=payload.email,
        password=payload.password,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    return LoginResponse(
        user=UserResponse.model_validate(user),
        tokens=_token_response(access_token, refresh_token),
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh the access token",
)
async def refresh(
    payload: RefreshRequest,
    request: Request,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> TokenResponse:
    """
    Exchange a valid refresh token for a new access/refresh token pair.

    Refresh tokens are rotated: the old refresh token is revoked.
    """
    ip_address, user_agent = get_client_info(request)
    _, access_token, refresh_token = await auth_service.refresh_tokens(
        refresh_token=payload.refresh_token,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    return _token_response(access_token, refresh_token)


@router.post(
    "/logout",
    response_model=MessageResponse,
    summary="Log out the current user",
)
async def logout(
    payload: LogoutRequest,
    request: Request,
    current_user: Annotated[User, Depends(get_current_active_user)],
    access_token: Annotated[str, Depends(get_bearer_token)],
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> MessageResponse:
    """
    Log out: revoke the access token (and refresh token, if provided).
    """
    ip_address, user_agent = get_client_info(request)
    await auth_service.logout(
        user=current_user,
        access_token=access_token,
        refresh_token=payload.refresh_token,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    return MessageResponse(message="Successfully logged out")


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get the current authenticated user",
)
async def me(
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> UserResponse:
    """
    Return the profile of the currently authenticated user.
    """
    return UserResponse.model_validate(current_user)
