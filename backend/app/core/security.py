"""
Security utilities for authentication.
Provides JWT token generation/validation and password hashing.
"""

import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Optional, Union
from uuid import UUID

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings
from app.core.exceptions import AuthenticationError
from app.core.logging import get_logger

logger = get_logger(__name__)

# Password hashing context using bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Token types
TOKEN_TYPE_ACCESS = "access"
TOKEN_TYPE_REFRESH = "refresh"

# Password policy
PASSWORD_MIN_LENGTH = 8
PASSWORD_SPECIAL_CHARS = "!@#$%^&*()-_=+[]{}|;:,.<>?/~`"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a bcrypt hash.

    Args:
        plain_password: Plain text password
        hashed_password: Bcrypt password hash

    Returns:
        bool: True if password matches, False otherwise
    """
    try:
        return bool(pwd_context.verify(plain_password, hashed_password))
    except Exception as e:
        logger.error(f"Password verification error: {e}")
        return False


def get_password_hash(password: str) -> str:
    """
    Hash a password using bcrypt.

    Args:
        password: Plain text password

    Returns:
        str: Bcrypt password hash
    """
    return str(pwd_context.hash(password))


def validate_password_strength(password: str) -> tuple[bool, Optional[str]]:
    """
    Validate password against the password policy.

    Policy: minimum 8 characters, at least one uppercase letter,
    one lowercase letter, one digit, and one special character.

    Args:
        password: Plain text password to validate

    Returns:
        tuple[bool, Optional[str]]: (is_valid, error_message)
    """
    if len(password) < PASSWORD_MIN_LENGTH:
        return False, f"Password must be at least {PASSWORD_MIN_LENGTH} characters long"
    if not any(c.isupper() for c in password):
        return False, "Password must contain at least one uppercase letter"
    if not any(c.islower() for c in password):
        return False, "Password must contain at least one lowercase letter"
    if not any(c.isdigit() for c in password):
        return False, "Password must contain at least one digit"
    if not any(c in PASSWORD_SPECIAL_CHARS for c in password):
        return False, "Password must contain at least one special character"
    return True, None


def _create_token(
    subject: Union[str, UUID],
    token_type: str,
    expires_delta: timedelta,
    extra_claims: Optional[dict[str, Any]] = None,
) -> str:
    """
    Create a signed JWT token.

    Args:
        subject: Token subject (user ID)
        token_type: Token type (access or refresh)
        expires_delta: Token lifetime
        extra_claims: Additional claims to embed in the token

    Returns:
        str: Encoded JWT token
    """
    now = datetime.now(timezone.utc)
    claims: dict[str, Any] = {
        "sub": str(subject),
        "type": token_type,
        "iat": now,
        "exp": now + expires_delta,
        "jti": secrets.token_hex(16),
    }
    if extra_claims:
        claims.update(extra_claims)
    return str(jwt.encode(claims, settings.jwt_secret_key, algorithm=settings.jwt_algorithm))


def create_access_token(
    subject: Union[str, UUID],
    expires_delta: Optional[timedelta] = None,
    extra_claims: Optional[dict[str, Any]] = None,
) -> str:
    """
    Create a JWT access token.

    Args:
        subject: Token subject (user ID)
        expires_delta: Optional custom expiration (defaults to config)
        extra_claims: Additional claims (e.g., role)

    Returns:
        str: Encoded JWT access token
    """
    delta = expires_delta or timedelta(minutes=settings.jwt_access_token_expire_minutes)
    return _create_token(subject, TOKEN_TYPE_ACCESS, delta, extra_claims)


def create_refresh_token(
    subject: Union[str, UUID],
    expires_delta: Optional[timedelta] = None,
) -> str:
    """
    Create a JWT refresh token.

    Args:
        subject: Token subject (user ID)
        expires_delta: Optional custom expiration (defaults to config)

    Returns:
        str: Encoded JWT refresh token
    """
    delta = expires_delta or timedelta(days=settings.jwt_refresh_token_expire_days)
    return _create_token(subject, TOKEN_TYPE_REFRESH, delta)


def decode_token(token: str) -> dict[str, Any]:
    """
    Decode and validate a JWT token.

    Args:
        token: Encoded JWT token

    Returns:
        dict[str, Any]: Decoded token claims

    Raises:
        AuthenticationError: If token is invalid or expired
    """
    try:
        claims: dict[str, Any] = jwt.decode(
            token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm]
        )
        return claims
    except JWTError as e:
        logger.debug(f"Token decode failed: {e}")
        raise AuthenticationError(message="Invalid or expired token")


def verify_token(token: str, token_type: str = TOKEN_TYPE_ACCESS) -> str:
    """
    Verify a JWT token and return its subject.

    Args:
        token: Encoded JWT token
        token_type: Expected token type (access or refresh)

    Returns:
        str: Token subject (user ID)

    Raises:
        AuthenticationError: If token is invalid, expired, or wrong type
    """
    claims = decode_token(token)
    if claims.get("type") != token_type:
        raise AuthenticationError(message=f"Invalid token type, expected {token_type}")
    subject = claims.get("sub")
    if not subject:
        raise AuthenticationError(message="Token missing subject")
    return str(subject)


def get_token_expiry(token: str) -> Optional[datetime]:
    """
    Get the expiration datetime of a JWT token.

    Args:
        token: Encoded JWT token

    Returns:
        Optional[datetime]: Expiration datetime (UTC), None if missing
    """
    claims = decode_token(token)
    exp = claims.get("exp")
    if exp is None:
        return None
    return datetime.fromtimestamp(exp, tz=timezone.utc)


def hash_token(token: str) -> str:
    """
    Hash a token for secure storage (e.g., in user_sessions.token_hash).

    Args:
        token: Token to hash

    Returns:
        str: SHA-256 hex digest of the token
    """
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def generate_verification_token(length: int = 32) -> str:
    """
    Generate a cryptographically secure random token
    (for email verification, password reset, etc.).

    Args:
        length: Number of random bytes

    Returns:
        str: URL-safe random token
    """
    return secrets.token_urlsafe(length)
