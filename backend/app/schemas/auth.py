"""
Authentication schemas.
Pydantic v2 models for auth API requests and responses.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.constants.roles import Role
from app.core.security import validate_password_strength


class RegisterRequest(BaseModel):
    """Request body for user registration."""

    email: EmailStr = Field(description="User email address")
    password: str = Field(min_length=8, max_length=128, description="Password")
    first_name: str = Field(min_length=1, max_length=100, description="First name")
    last_name: str = Field(min_length=1, max_length=100, description="Last name")
    role_id: Role = Field(default=Role.RESEARCHER, description="Requested role")
    organization: Optional[str] = Field(default=None, max_length=255)
    phone: Optional[str] = Field(default=None, max_length=20)

    @field_validator("password")
    @classmethod
    def check_password_strength(cls, v: str) -> str:
        """Enforce the password policy."""
        is_valid, error = validate_password_strength(v)
        if not is_valid:
            raise ValueError(error)
        return v


class LoginRequest(BaseModel):
    """Request body for user login."""

    email: EmailStr = Field(description="User email address")
    password: str = Field(description="Password")


class RefreshRequest(BaseModel):
    """Request body for token refresh."""

    refresh_token: str = Field(description="Refresh token")


class LogoutRequest(BaseModel):
    """Request body for logout."""

    refresh_token: Optional[str] = Field(
        default=None,
        description="Refresh token to revoke (optional)",
    )


class TokenResponse(BaseModel):
    """Access/refresh token pair response."""

    access_token: str = Field(description="JWT access token")
    refresh_token: str = Field(description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(description="Access token lifetime in seconds")


class UserResponse(BaseModel):
    """Public user representation."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(description="User ID")
    email: EmailStr = Field(description="Email address")
    first_name: str = Field(description="First name")
    last_name: str = Field(description="Last name")
    role_id: str = Field(description="Role identifier")
    organization: Optional[str] = Field(default=None, description="Organization")
    phone: Optional[str] = Field(default=None, description="Phone number")
    is_active: bool = Field(description="Whether the account is active")
    is_verified: bool = Field(description="Whether the email is verified")
    last_login: Optional[datetime] = Field(default=None, description="Last login time")
    created_at: datetime = Field(description="Account creation time")


class LoginResponse(BaseModel):
    """Login response with tokens and user profile."""

    user: UserResponse = Field(description="Authenticated user")
    tokens: TokenResponse = Field(description="Token pair")


class MessageResponse(BaseModel):
    """Simple message response."""

    message: str = Field(description="Result message")
