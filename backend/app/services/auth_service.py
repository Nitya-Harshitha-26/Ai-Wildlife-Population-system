"""
Authentication service.
Business logic for registration, login, token refresh, logout,
JWT validation, account lockout, and audit logging.
"""

from datetime import datetime, timedelta, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.roles import Role as RoleEnum
from app.core.audit_service import AuditService
from app.core.config import settings
from app.core.exceptions import AuthenticationError, ConflictError, ValidationError
from app.core.logging import get_logger
from app.core.redis_blacklist import TokenBlacklist, token_blacklist
from app.core.security import (
    TOKEN_TYPE_REFRESH,
    create_access_token,
    create_refresh_token,
    get_password_hash,
    get_token_expiry,
    hash_token,
    validate_password_strength,
    verify_password,
    verify_token,
)
from app.db.models import User
from app.repositories.auth_repository import AuthRepository

logger = get_logger(__name__)

# Account lockout policy
MAX_FAILED_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION_MINUTES = 15


class AuthService:
    """
    Service encapsulating authentication business logic.

    Args:
        session: Database session
        blacklist: Redis token blacklist (defaults to global instance)
    """

    def __init__(
        self,
        session: AsyncSession,
        blacklist: Optional[TokenBlacklist] = None,
    ) -> None:
        """
        Initialize the auth service.

        Args:
            session: Database session
            blacklist: Redis token blacklist (defaults to global instance)
        """
        self.session = session
        self.repository = AuthRepository(session)
        self.audit = AuditService(session)
        self.blacklist = blacklist or token_blacklist

    # -------------------------------------------------------------------
    # Registration
    # -------------------------------------------------------------------

    async def register(
        self,
        email: str,
        password: str,
        first_name: str,
        last_name: str,
        role_id: str = RoleEnum.RESEARCHER.value,
        organization: Optional[str] = None,
        phone: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> User:
        """
        Register a new user account.

        Args:
            email: User email address
            password: Plain text password
            first_name: First name
            last_name: Last name
            role_id: Role identifier (defaults to researcher)
            organization: Optional organization name
            phone: Optional phone number
            ip_address: Client IP address for auditing
            user_agent: Client user agent for auditing

        Returns:
            User: Created user

        Raises:
            ConflictError: If the email is already registered
            ValidationError: If the password or role is invalid
        """
        is_valid, error = validate_password_strength(password)
        if not is_valid:
            raise ValidationError(message=error or "Invalid password")

        if await self.repository.email_exists(email):
            raise ConflictError(message="A user with this email already exists")

        role = await self.repository.get_role(role_id)
        if role is None:
            raise ValidationError(message=f"Unknown role: {role_id}")

        user = await self.repository.create_user(
            {
                "email": email.lower(),
                "password_hash": get_password_hash(password),
                "first_name": first_name,
                "last_name": last_name,
                "role_id": role_id,
                "organization": organization,
                "phone": phone,
                # TODO: email verification flow (send verification email)
                "is_verified": False,
            }
        )

        await self.audit.log_registration(
            user_id=user.id,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        logger.info(f"Registered new user {user.email}")
        return user

    # -------------------------------------------------------------------
    # Login
    # -------------------------------------------------------------------

    async def login(
        self,
        email: str,
        password: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> tuple[User, str, str]:
        """
        Authenticate a user and issue an access/refresh token pair.

        Applies account lockout after repeated failed attempts.

        Args:
            email: User email address
            password: Plain text password
            ip_address: Client IP address for auditing
            user_agent: Client user agent for auditing

        Returns:
            tuple[User, str, str]: (user, access_token, refresh_token)

        Raises:
            AuthenticationError: If credentials are invalid or account is locked/inactive
        """
        user = await self.repository.get_user_by_email(email)

        if user is None:
            await self.audit.log_failed_login(
                email=email,
                reason="User not found",
                ip_address=ip_address,
                user_agent=user_agent,
            )
            raise AuthenticationError(message="Invalid email or password")

        now = datetime.utcnow()

        if user.locked_until and now < user.locked_until:
            await self.audit.log_failed_login(
                email=email,
                reason="Account locked",
                user_id=user.id,
                ip_address=ip_address,
                user_agent=user_agent,
            )
            raise AuthenticationError(
                message="Account is temporarily locked due to repeated failed login attempts"
            )

        if not user.is_active:
            await self.audit.log_failed_login(
                email=email,
                reason="Account inactive",
                user_id=user.id,
                ip_address=ip_address,
                user_agent=user_agent,
            )
            raise AuthenticationError(message="Account is deactivated")

        if not verify_password(password, user.password_hash):
            locked_until = None
            if user.failed_login_attempts + 1 >= MAX_FAILED_LOGIN_ATTEMPTS:
                locked_until = now + timedelta(minutes=LOCKOUT_DURATION_MINUTES)
                logger.warning(f"Account locked for user {user.email}")
            await self.repository.record_failed_login(user, locked_until=locked_until)
            await self.audit.log_failed_login(
                email=email,
                reason="Invalid password",
                user_id=user.id,
                ip_address=ip_address,
                user_agent=user_agent,
            )
            raise AuthenticationError(message="Invalid email or password")

        await self.repository.update_last_login(user, now)

        access_token, refresh_token = await self._issue_tokens(
            user,
            ip_address=ip_address,
            user_agent=user_agent,
        )

        await self.audit.log_login(
            user_id=user.id,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        logger.info(f"User {user.email} logged in")
        return user, access_token, refresh_token

    # -------------------------------------------------------------------
    # Token refresh
    # -------------------------------------------------------------------

    async def refresh_tokens(
        self,
        refresh_token: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> tuple[User, str, str]:
        """
        Rotate a refresh token: validate, revoke, and issue a new pair.

        Args:
            refresh_token: Current refresh token
            ip_address: Client IP address for auditing
            user_agent: Client user agent for auditing

        Returns:
            tuple[User, str, str]: (user, new_access_token, new_refresh_token)

        Raises:
            AuthenticationError: If the refresh token is invalid, revoked, or unknown
        """
        if await self.blacklist.is_blacklisted(refresh_token):
            raise AuthenticationError(message="Token has been revoked")

        subject = verify_token(refresh_token, token_type=TOKEN_TYPE_REFRESH)

        session_record = await self.repository.get_session_by_token_hash(hash_token(refresh_token))
        if session_record is None:
            raise AuthenticationError(message="Invalid or expired token")

        user = await self.repository.get_user_by_id(UUID(subject))
        if user is None or not user.is_active:
            raise AuthenticationError(message="User not found or inactive")

        # Rotate: revoke old refresh token and remove its session
        await self.blacklist.add_to_blacklist(refresh_token)
        await self.repository.delete_session(session_record)

        access_token, new_refresh_token = await self._issue_tokens(
            user,
            ip_address=ip_address,
            user_agent=user_agent,
        )

        await self.audit.log_token_refresh(
            user_id=user.id,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        return user, access_token, new_refresh_token

    # -------------------------------------------------------------------
    # Logout
    # -------------------------------------------------------------------

    async def logout(
        self,
        user: User,
        access_token: str,
        refresh_token: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> None:
        """
        Log a user out: revoke tokens and remove the session.

        Args:
            user: Authenticated user
            access_token: Access token to revoke
            refresh_token: Refresh token to revoke (optional)
            ip_address: Client IP address for auditing
            user_agent: Client user agent for auditing
        """
        await self.blacklist.add_to_blacklist(access_token)

        if refresh_token:
            await self.blacklist.add_to_blacklist(refresh_token)
            session_record = await self.repository.get_session_by_token_hash(
                hash_token(refresh_token)
            )
            if session_record and str(session_record.user_id) == str(user.id):
                await self.repository.delete_session(session_record)

        await self.audit.log_logout(
            user_id=user.id,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        logger.info(f"User {user.email} logged out")

    # -------------------------------------------------------------------
    # Token validation
    # -------------------------------------------------------------------

    async def validate_access_token(self, token: str) -> User:
        """
        Validate an access token and resolve the current user.

        Args:
            token: JWT access token

        Returns:
            User: Authenticated user

        Raises:
            AuthenticationError: If the token is invalid, revoked, or user is inactive
        """
        if await self.blacklist.is_blacklisted(token):
            raise AuthenticationError(message="Token has been revoked")

        subject = verify_token(token)

        user = await self.repository.get_user_by_id(UUID(subject))
        if user is None:
            raise AuthenticationError(message="User not found")
        if not user.is_active:
            raise AuthenticationError(message="Account is deactivated")
        return user

    # -------------------------------------------------------------------
    # Internal helpers
    # -------------------------------------------------------------------

    async def _issue_tokens(
        self,
        user: User,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> tuple[str, str]:
        """
        Issue an access/refresh token pair and persist the refresh session.

        Args:
            user: Authenticated user
            ip_address: Client IP address
            user_agent: Client user agent

        Returns:
            tuple[str, str]: (access_token, refresh_token)
        """
        access_token = create_access_token(
            subject=user.id,
            extra_claims={"role": user.role_id},
        )
        refresh_token = create_refresh_token(subject=user.id)

        expires_at = get_token_expiry(refresh_token) or (
            datetime.now(timezone.utc) + timedelta(days=settings.jwt_refresh_token_expire_days)
        )

        await self.repository.create_session(
            user_id=user.id,
            token_hash=hash_token(refresh_token),
            expires_at=expires_at.replace(tzinfo=None),
            ip_address=ip_address,
            user_agent=user_agent,
        )
        return access_token, refresh_token
