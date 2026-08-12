"""
Auth repository.
Data access for users, roles, and user sessions used by authentication.
"""

from datetime import datetime
from typing import Any, Optional, Union
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.logging import get_logger
from app.db.models import Role, User, UserSession

logger = get_logger(__name__)


class AuthRepository:
    """
    Repository for authentication-related data access.

    Args:
        session: Database session
    """

    def __init__(self, session: AsyncSession) -> None:
        """
        Initialize auth repository.

        Args:
            session: Database session
        """
        self.session = session

    # -------------------------------------------------------------------
    # User queries
    # -------------------------------------------------------------------

    async def get_user_by_email(self, email: str) -> Optional[User]:
        """
        Get a user by email (case-insensitive), with role loaded.

        Args:
            email: User email address

        Returns:
            Optional[User]: User if found, None otherwise
        """
        result = await self.session.execute(
            select(User)
            .options(selectinload(User.role))
            .where(User.email == email.lower(), User.deleted_at.is_(None))
        )
        return result.scalar_one_or_none()

    async def get_user_by_id(self, user_id: Union[UUID, str]) -> Optional[User]:
        """
        Get a user by ID, with role loaded.

        Args:
            user_id: User ID

        Returns:
            Optional[User]: User if found, None otherwise
        """
        result = await self.session.execute(
            select(User)
            .options(selectinload(User.role))
            .where(User.id == user_id, User.deleted_at.is_(None))
        )
        return result.scalar_one_or_none()

    async def email_exists(self, email: str) -> bool:
        """
        Check whether a user with the given email already exists.

        Args:
            email: User email address

        Returns:
            bool: True if a user exists with the email
        """
        result = await self.session.execute(select(User.id).where(User.email == email.lower()))
        return result.scalar_one_or_none() is not None

    async def create_user(self, user_data: dict[str, Any]) -> User:
        """
        Create a new user record.

        Args:
            user_data: User field values (email, password_hash, names, role_id, ...)

        Returns:
            User: Created user with role loaded
        """
        user = User(**user_data)
        self.session.add(user)
        await self.session.flush()
        await self.session.refresh(user, attribute_names=["role"])
        logger.info(f"Created user with id {user.id}")
        return user

    async def get_role(self, role_id: str) -> Optional[Role]:
        """
        Get a role by ID.

        Args:
            role_id: Role identifier (e.g., "researcher")

        Returns:
            Optional[Role]: Role if found, None otherwise
        """
        result = await self.session.execute(select(Role).where(Role.id == role_id))
        return result.scalar_one_or_none()

    # -------------------------------------------------------------------
    # Login attempt tracking
    # -------------------------------------------------------------------

    async def update_last_login(self, user: User, login_at: datetime) -> None:
        """
        Record a successful login and reset failed attempt counters.

        Args:
            user: User record
            login_at: Login timestamp
        """
        user.last_login = login_at
        user.failed_login_attempts = 0
        user.locked_until = None
        await self.session.flush()

    async def record_failed_login(
        self,
        user: User,
        locked_until: Optional[datetime] = None,
    ) -> None:
        """
        Increment failed login attempts and optionally lock the account.

        Args:
            user: User record
            locked_until: Lock expiry if the account should be locked
        """
        user.failed_login_attempts += 1
        if locked_until is not None:
            user.locked_until = locked_until
        await self.session.flush()

    # -------------------------------------------------------------------
    # Session management
    # -------------------------------------------------------------------

    async def create_session(
        self,
        user_id: Union[UUID, str],
        token_hash: str,
        expires_at: datetime,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        device_info: Optional[dict[str, Any]] = None,
    ) -> UserSession:
        """
        Create a user session for a refresh token.

        Args:
            user_id: User ID
            token_hash: SHA-256 hash of the refresh token
            expires_at: Session expiry
            ip_address: Client IP address
            user_agent: Client user agent
            device_info: Structured device information

        Returns:
            UserSession: Created session record
        """
        session_record = UserSession(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
            ip_address=ip_address,
            user_agent=user_agent,
            device_info=device_info,
        )
        self.session.add(session_record)
        await self.session.flush()
        return session_record

    async def get_session_by_token_hash(self, token_hash: str) -> Optional[UserSession]:
        """
        Get a session by refresh-token hash.

        Args:
            token_hash: SHA-256 hash of the refresh token

        Returns:
            Optional[UserSession]: Session if found, None otherwise
        """
        result = await self.session.execute(
            select(UserSession).where(UserSession.token_hash == token_hash)
        )
        return result.scalar_one_or_none()

    async def delete_session(self, session_record: UserSession) -> None:
        """
        Delete a user session.

        Args:
            session_record: Session to delete
        """
        await self.session.delete(session_record)
        await self.session.flush()

    async def delete_sessions_for_user(self, user_id: Union[UUID, str]) -> int:
        """
        Delete all sessions for a user (logout from all devices).

        Args:
            user_id: User ID

        Returns:
            int: Number of deleted sessions
        """
        result = await self.session.execute(
            delete(UserSession).where(UserSession.user_id == user_id)
        )
        await self.session.flush()
        return result.rowcount or 0
