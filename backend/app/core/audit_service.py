"""
Reusable audit logging service.
Persists security and business events to the audit_logs table.
Audit failures never break the calling flow.
"""

from typing import Any, Optional, Union
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.db.models import AuditLog

logger = get_logger(__name__)


# Audit action constants
class AuditAction:
    """Well-known audit action names."""

    LOGIN = "auth.login"
    LOGIN_FAILED = "auth.login_failed"
    LOGOUT = "auth.logout"
    REGISTER = "auth.register"
    TOKEN_REFRESH = "auth.token_refresh"
    PASSWORD_CHANGE = "auth.password_change"
    ROLE_CHANGE = "auth.role_change"
    ACCOUNT_LOCKED = "auth.account_locked"


class AuditService:
    """
    Service for writing structured audit log entries.

    Reusable by any module that needs to record auditable events.
    """

    def __init__(self, session: AsyncSession) -> None:
        """
        Initialize the audit service.

        Args:
            session: Database session
        """
        self.session = session

    async def log_event(
        self,
        action: str,
        resource_type: str,
        user_id: Optional[Union[UUID, str]] = None,
        resource_id: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        details: Optional[dict[str, Any]] = None,
        error_message: Optional[str] = None,
        status_code: Optional[int] = None,
    ) -> Optional[AuditLog]:
        """
        Persist a generic audit event.

        Args:
            action: Action name (e.g., "auth.login")
            resource_type: Affected resource type (e.g., "user")
            user_id: Acting user's ID (None for anonymous events)
            resource_id: Affected resource ID
            ip_address: Client IP address
            user_agent: Client user agent string
            details: Additional structured details
            error_message: Error message for failed events
            status_code: HTTP status code, if applicable

        Returns:
            Optional[AuditLog]: Created audit log entry, or None on failure
        """
        try:
            entry = AuditLog(
                user_id=user_id,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                ip_address=ip_address,
                user_agent=user_agent,
                details=details,
                error_message=error_message,
                status_code=status_code,
            )
            self.session.add(entry)
            await self.session.flush()
            return entry
        except Exception as e:
            # Audit logging must never break the application flow
            logger.error(f"Failed to write audit log ({action}): {e}")
            return None

    async def log_login(
        self,
        user_id: Union[UUID, str],
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> Optional[AuditLog]:
        """Record a successful login."""
        return await self.log_event(
            action=AuditAction.LOGIN,
            resource_type="user",
            user_id=user_id,
            resource_id=str(user_id),
            ip_address=ip_address,
            user_agent=user_agent,
        )

    async def log_failed_login(
        self,
        email: str,
        reason: str,
        user_id: Optional[Union[UUID, str]] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> Optional[AuditLog]:
        """Record a failed login attempt."""
        return await self.log_event(
            action=AuditAction.LOGIN_FAILED,
            resource_type="user",
            user_id=user_id,
            ip_address=ip_address,
            user_agent=user_agent,
            details={"email": email},
            error_message=reason,
        )

    async def log_logout(
        self,
        user_id: Union[UUID, str],
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> Optional[AuditLog]:
        """Record a logout."""
        return await self.log_event(
            action=AuditAction.LOGOUT,
            resource_type="user",
            user_id=user_id,
            resource_id=str(user_id),
            ip_address=ip_address,
            user_agent=user_agent,
        )

    async def log_registration(
        self,
        user_id: Union[UUID, str],
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> Optional[AuditLog]:
        """Record a new user registration."""
        return await self.log_event(
            action=AuditAction.REGISTER,
            resource_type="user",
            user_id=user_id,
            resource_id=str(user_id),
            ip_address=ip_address,
            user_agent=user_agent,
        )

    async def log_token_refresh(
        self,
        user_id: Union[UUID, str],
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> Optional[AuditLog]:
        """Record a token refresh."""
        return await self.log_event(
            action=AuditAction.TOKEN_REFRESH,
            resource_type="user",
            user_id=user_id,
            resource_id=str(user_id),
            ip_address=ip_address,
            user_agent=user_agent,
        )

    async def log_password_change(
        self,
        user_id: Union[UUID, str],
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> Optional[AuditLog]:
        """Record a password change."""
        return await self.log_event(
            action=AuditAction.PASSWORD_CHANGE,
            resource_type="user",
            user_id=user_id,
            resource_id=str(user_id),
            ip_address=ip_address,
            user_agent=user_agent,
        )

    async def log_role_change(
        self,
        user_id: Union[UUID, str],
        old_role: str,
        new_role: str,
        changed_by: Optional[Union[UUID, str]] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> Optional[AuditLog]:
        """Record a role change."""
        return await self.log_event(
            action=AuditAction.ROLE_CHANGE,
            resource_type="user",
            user_id=changed_by,
            resource_id=str(user_id),
            ip_address=ip_address,
            user_agent=user_agent,
            details={"old_role": old_role, "new_role": new_role},
        )
