"""
Authentication domain events.
Lightweight event objects for audit trail and future event-driven integrations.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID


def _utcnow() -> datetime:
    """Current UTC datetime."""
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class AuthEvent:
    """Base class for authentication domain events."""

    user_id: UUID
    occurred_at: datetime = field(default_factory=_utcnow)
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None


@dataclass(frozen=True)
class UserRegisteredEvent(AuthEvent):
    """A new user account was registered."""

    email: str = ""
    role_id: str = ""


@dataclass(frozen=True)
class UserLoggedInEvent(AuthEvent):
    """A user successfully logged in."""


@dataclass(frozen=True)
class UserLoggedOutEvent(AuthEvent):
    """A user logged out."""


@dataclass(frozen=True)
class TokenRefreshedEvent(AuthEvent):
    """A user's access token was refreshed."""


@dataclass(frozen=True)
class PasswordChangedEvent(AuthEvent):
    """A user changed their password."""


@dataclass(frozen=True)
class FailedLoginAttemptEvent(AuthEvent):
    """A login attempt failed."""

    email: str = ""
    reason: str = ""


@dataclass(frozen=True)
class AccountLockedEvent(AuthEvent):
    """An account was locked after repeated failed logins."""

    locked_until: Optional[datetime] = None
