"""
Unit tests for security utilities (JWT, password hashing, token helpers).
"""

from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest

from app.core.exceptions import AuthenticationError
from app.core.security import (
    TOKEN_TYPE_ACCESS,
    TOKEN_TYPE_REFRESH,
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_verification_token,
    get_password_hash,
    get_token_expiry,
    hash_token,
    validate_password_strength,
    verify_password,
    verify_token,
)


class TestPasswordHashing:
    """Tests for password hashing and verification."""

    def test_hash_and_verify(self):
        password = "Str0ng!Pass"
        hashed = get_password_hash(password)
        assert hashed != password
        assert verify_password(password, hashed) is True

    def test_verify_wrong_password(self):
        hashed = get_password_hash("Str0ng!Pass")
        assert verify_password("WrongPass1!", hashed) is False

    def test_verify_invalid_hash(self):
        assert verify_password("anything", "not-a-hash") is False


class TestPasswordStrength:
    """Tests for the password policy."""

    def test_valid_password(self):
        is_valid, error = validate_password_strength("Str0ng!Pass")
        assert is_valid is True
        assert error is None

    @pytest.mark.parametrize(
        "password",
        [
            "Sh0rt!",  # too short
            "alllower1!",  # no uppercase
            "ALLUPPER1!",  # no lowercase
            "NoDigits!!",  # no digit
            "NoSpecial1",  # no special char
        ],
    )
    def test_invalid_passwords(self, password):
        is_valid, error = validate_password_strength(password)
        assert is_valid is False
        assert error is not None


class TestJwtTokens:
    """Tests for JWT creation and validation."""

    def test_access_token_roundtrip(self):
        user_id = uuid4()
        token = create_access_token(user_id, extra_claims={"role": "researcher"})
        claims = decode_token(token)
        assert claims["sub"] == str(user_id)
        assert claims["type"] == TOKEN_TYPE_ACCESS
        assert claims["role"] == "researcher"
        assert "jti" in claims

    def test_refresh_token_roundtrip(self):
        user_id = uuid4()
        token = create_refresh_token(user_id)
        claims = decode_token(token)
        assert claims["sub"] == str(user_id)
        assert claims["type"] == TOKEN_TYPE_REFRESH

    def test_verify_token_returns_subject(self):
        user_id = uuid4()
        token = create_access_token(user_id)
        assert verify_token(token) == str(user_id)

    def test_verify_token_wrong_type(self):
        token = create_refresh_token(uuid4())
        with pytest.raises(AuthenticationError):
            verify_token(token, token_type=TOKEN_TYPE_ACCESS)

    def test_expired_token_rejected(self):
        token = create_access_token(uuid4(), expires_delta=timedelta(seconds=-10))
        with pytest.raises(AuthenticationError):
            decode_token(token)

    def test_invalid_token_rejected(self):
        with pytest.raises(AuthenticationError):
            decode_token("not.a.token")

    def test_get_token_expiry(self):
        token = create_access_token(uuid4(), expires_delta=timedelta(minutes=5))
        expiry = get_token_expiry(token)
        assert expiry is not None
        remaining = expiry - datetime.now(timezone.utc)
        assert timedelta(minutes=4) < remaining <= timedelta(minutes=5)


class TestTokenHelpers:
    """Tests for token hashing and generation helpers."""

    def test_hash_token_deterministic(self):
        token = "some-token"
        assert hash_token(token) == hash_token(token)
        assert len(hash_token(token)) == 64

    def test_generate_verification_token_unique(self):
        assert generate_verification_token() != generate_verification_token()
