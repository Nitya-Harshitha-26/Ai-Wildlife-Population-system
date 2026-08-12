"""
Redis-based JWT token blacklist.
Revoked tokens are stored with a TTL matching their remaining lifetime,
so blacklist entries expire automatically.
"""

from datetime import datetime, timezone
from typing import Optional

import redis.asyncio as redis

from app.core.logging import get_logger
from app.core.security import decode_token, hash_token
from app.db.redis import get_redis_client

logger = get_logger(__name__)

# Key prefix for blacklisted tokens
BLACKLIST_KEY_PREFIX = "auth:blacklist:"


class TokenBlacklist:
    """
    Manages revoked JWT tokens in Redis.

    Tokens are stored by their SHA-256 hash with a TTL equal to
    the token's remaining lifetime.
    """

    def __init__(self, client: Optional[redis.Redis] = None) -> None:
        """
        Initialize the token blacklist.

        Args:
            client: Optional Redis client (defaults to global client)
        """
        self._client = client

    def _get_redis(self) -> redis.Redis:
        """
        Get the Redis client.

        Returns:
            redis.Redis: Redis client instance
        """
        if self._client is not None:
            return self._client
        return get_redis_client()

    @staticmethod
    def _key(token: str) -> str:
        """Build the Redis key for a token."""
        return f"{BLACKLIST_KEY_PREFIX}{hash_token(token)}"

    async def add_to_blacklist(self, token: str) -> bool:
        """
        Add a token to the blacklist with TTL matching its expiration.

        Args:
            token: JWT token to revoke

        Returns:
            bool: True if the token was blacklisted, False otherwise
        """
        try:
            claims = decode_token(token)
            exp = claims.get("exp")
            now = datetime.now(timezone.utc).timestamp()
            ttl = int(exp - now) if exp else 0
            if ttl <= 0:
                # Token already expired; nothing to blacklist
                return True
            client = self._get_redis()
            await client.setex(self._key(token), ttl, "revoked")
            logger.info("Token added to blacklist")
            return True
        except Exception as e:
            logger.error(f"Failed to blacklist token: {e}")
            return False

    async def is_blacklisted(self, token: str) -> bool:
        """
        Check whether a token has been revoked.

        Args:
            token: JWT token to check

        Returns:
            bool: True if the token is blacklisted, False otherwise
        """
        try:
            client = self._get_redis()
            return bool(await client.exists(self._key(token)) > 0)
        except Exception as e:
            # Fail-safe: if Redis is unavailable, treat token as not blacklisted
            # but log the error for monitoring.
            logger.error(f"Failed to check token blacklist: {e}")
            return False

    async def remove_from_blacklist(self, token: str) -> bool:
        """
        Remove a token from the blacklist.

        Args:
            token: JWT token to un-revoke

        Returns:
            bool: True if removal succeeded, False otherwise
        """
        try:
            client = self._get_redis()
            await client.delete(self._key(token))
            return True
        except Exception as e:
            logger.error(f"Failed to remove token from blacklist: {e}")
            return False


# Global token blacklist instance
token_blacklist = TokenBlacklist()
