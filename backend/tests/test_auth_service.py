"""
Unit tests for AuthService with mocked repository, audit, and blacklist.
"""

from datetime import datetime, timedelta
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from app.core.exceptions import AuthenticationError, ConflictError, ValidationError
from app.core.security import create_refresh_token, get_password_hash, hash_token
from app.services.auth_service import (
    LOCKOUT_DURATION_MINUTES,
    MAX_FAILED_LOGIN_ATTEMPTS,
    AuthService,
)

PASSWORD = "Str0ng!Pass"


def make_user(**overrides):
    """Build a mock user with sensible defaults."""
    user = MagicMock()
    user.id = overrides.get("id", uuid4())
    user.email = overrides.get("email", "user@example.com")
    user.password_hash = overrides.get("password_hash", get_password_hash(PASSWORD))
    user.role_id = overrides.get("role_id", "researcher")
    user.is_active = overrides.get("is_active", True)
    user.failed_login_attempts = overrides.get("failed_login_attempts", 0)
    user.locked_until = overrides.get("locked_until", None)
    return user


@pytest.fixture
def service():
    """AuthService with fully mocked collaborators."""
    svc = AuthService(session=MagicMock())
    svc.repository = AsyncMock()
    svc.audit = AsyncMock()
    svc.blacklist = AsyncMock()
    svc.blacklist.is_blacklisted.return_value = False
    return svc


class TestRegister:
    """Tests for user registration."""

    async def test_register_success(self, service):
        service.repository.email_exists.return_value = False
        service.repository.get_role.return_value = MagicMock(id="researcher")
        created = make_user()
        service.repository.create_user.return_value = created

        user = await service.register(
            email="New@Example.com",
            password=PASSWORD,
            first_name="New",
            last_name="User",
        )

        assert user is created
        create_kwargs = service.repository.create_user.call_args.args[0]
        assert create_kwargs["email"] == "new@example.com"
        assert create_kwargs["password_hash"] != PASSWORD
        service.audit.log_registration.assert_awaited_once()

    async def test_register_duplicate_email(self, service):
        service.repository.email_exists.return_value = True
        with pytest.raises(ConflictError):
            await service.register(
                email="user@example.com",
                password=PASSWORD,
                first_name="A",
                last_name="B",
            )

    async def test_register_weak_password(self, service):
        with pytest.raises(ValidationError):
            await service.register(
                email="user@example.com",
                password="weak",
                first_name="A",
                last_name="B",
            )

    async def test_register_unknown_role(self, service):
        service.repository.email_exists.return_value = False
        service.repository.get_role.return_value = None
        with pytest.raises(ValidationError):
            await service.register(
                email="user@example.com",
                password=PASSWORD,
                first_name="A",
                last_name="B",
                role_id="nonexistent",
            )


class TestLogin:
    """Tests for login and account lockout."""

    async def test_login_success(self, service):
        user = make_user()
        service.repository.get_user_by_email.return_value = user

        result_user, access_token, refresh_token = await service.login(
            email=user.email, password=PASSWORD
        )

        assert result_user is user
        assert access_token and refresh_token
        service.repository.update_last_login.assert_awaited_once()
        service.repository.create_session.assert_awaited_once()
        service.audit.log_login.assert_awaited_once()

    async def test_login_unknown_user(self, service):
        service.repository.get_user_by_email.return_value = None
        with pytest.raises(AuthenticationError):
            await service.login(email="ghost@example.com", password=PASSWORD)
        service.audit.log_failed_login.assert_awaited_once()

    async def test_login_wrong_password(self, service):
        user = make_user()
        service.repository.get_user_by_email.return_value = user
        with pytest.raises(AuthenticationError):
            await service.login(email=user.email, password="WrongPass1!")
        service.repository.record_failed_login.assert_awaited_once()
        # Not enough failures to lock
        assert service.repository.record_failed_login.call_args.kwargs["locked_until"] is None

    async def test_login_locks_account_after_max_failures(self, service):
        user = make_user(failed_login_attempts=MAX_FAILED_LOGIN_ATTEMPTS - 1)
        service.repository.get_user_by_email.return_value = user
        with pytest.raises(AuthenticationError):
            await service.login(email=user.email, password="WrongPass1!")
        locked_until = service.repository.record_failed_login.call_args.kwargs["locked_until"]
        assert locked_until is not None
        assert locked_until > datetime.utcnow()
        assert locked_until <= datetime.utcnow() + timedelta(minutes=LOCKOUT_DURATION_MINUTES)

    async def test_login_locked_account(self, service):
        user = make_user(locked_until=datetime.utcnow() + timedelta(minutes=10))
        service.repository.get_user_by_email.return_value = user
        with pytest.raises(AuthenticationError):
            await service.login(email=user.email, password=PASSWORD)

    async def test_login_inactive_account(self, service):
        user = make_user(is_active=False)
        service.repository.get_user_by_email.return_value = user
        with pytest.raises(AuthenticationError):
            await service.login(email=user.email, password=PASSWORD)


class TestRefreshTokens:
    """Tests for refresh token rotation."""

    async def test_refresh_success(self, service):
        user = make_user()
        refresh_token = create_refresh_token(user.id)
        service.repository.get_session_by_token_hash.return_value = MagicMock()
        service.repository.get_user_by_id.return_value = user

        result_user, new_access, new_refresh = await service.refresh_tokens(refresh_token)

        assert result_user is user
        assert new_access and new_refresh
        assert new_refresh != refresh_token
        service.blacklist.add_to_blacklist.assert_awaited_once_with(refresh_token)
        service.repository.delete_session.assert_awaited_once()

    async def test_refresh_blacklisted_token(self, service):
        service.blacklist.is_blacklisted.return_value = True
        with pytest.raises(AuthenticationError):
            await service.refresh_tokens(create_refresh_token(uuid4()))

    async def test_refresh_unknown_session(self, service):
        service.repository.get_session_by_token_hash.return_value = None
        with pytest.raises(AuthenticationError):
            await service.refresh_tokens(create_refresh_token(uuid4()))

    async def test_refresh_invalid_token(self, service):
        with pytest.raises(AuthenticationError):
            await service.refresh_tokens("not-a-token")


class TestLogout:
    """Tests for logout."""

    async def test_logout_revokes_tokens_and_session(self, service):
        user = make_user()
        refresh_token = create_refresh_token(user.id)
        session_record = MagicMock()
        session_record.user_id = user.id
        service.repository.get_session_by_token_hash.return_value = session_record

        await service.logout(
            user=user,
            access_token="access-token",
            refresh_token=refresh_token,
        )

        assert service.blacklist.add_to_blacklist.await_count == 2
        service.repository.get_session_by_token_hash.assert_awaited_once_with(
            hash_token(refresh_token)
        )
        service.repository.delete_session.assert_awaited_once_with(session_record)
        service.audit.log_logout.assert_awaited_once()

    async def test_logout_without_refresh_token(self, service):
        user = make_user()
        await service.logout(user=user, access_token="access-token")
        service.blacklist.add_to_blacklist.assert_awaited_once_with("access-token")
        service.repository.delete_session.assert_not_awaited()


class TestValidateAccessToken:
    """Tests for access token validation."""

    async def test_validate_success(self, service):
        user = make_user()
        from app.core.security import create_access_token

        token = create_access_token(user.id)
        service.repository.get_user_by_id.return_value = user
        assert await service.validate_access_token(token) is user

    async def test_validate_blacklisted(self, service):
        service.blacklist.is_blacklisted.return_value = True
        with pytest.raises(AuthenticationError):
            await service.validate_access_token("any-token")

    async def test_validate_user_not_found(self, service):
        from app.core.security import create_access_token

        token = create_access_token(uuid4())
        service.repository.get_user_by_id.return_value = None
        with pytest.raises(AuthenticationError):
            await service.validate_access_token(token)

    async def test_validate_inactive_user(self, service):
        from app.core.security import create_access_token

        user = make_user(is_active=False)
        token = create_access_token(user.id)
        service.repository.get_user_by_id.return_value = user
        with pytest.raises(AuthenticationError):
            await service.validate_access_token(token)
