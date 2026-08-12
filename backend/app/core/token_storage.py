"""
Token storage abstraction layer.
Enables swapping token delivery strategies (response body vs httpOnly cookies)
without changing authentication business logic.
"""

from abc import ABC, abstractmethod
from typing import Optional

from app.core.logging import get_logger

logger = get_logger(__name__)


class TokenStorageStrategy(ABC):
    """
    Abstract strategy for storing and retrieving tokens.

    Concrete implementations decide where tokens live
    (in-memory for tests, httpOnly cookies for production, etc.).
    """

    @abstractmethod
    def store_token(self, key: str, token: str) -> None:
        """
        Store a token under a key.

        Args:
            key: Storage key (e.g., "access_token")
            token: Token value
        """

    @abstractmethod
    def retrieve_token(self, key: str) -> Optional[str]:
        """
        Retrieve a token by key.

        Args:
            key: Storage key

        Returns:
            Optional[str]: Token value if present, None otherwise
        """

    @abstractmethod
    def remove_token(self, key: str) -> None:
        """
        Remove a token by key.

        Args:
            key: Storage key
        """


class InMemoryTokenStorage(TokenStorageStrategy):
    """In-memory token storage. Intended for testing only."""

    def __init__(self) -> None:
        self._store: dict[str, str] = {}

    def store_token(self, key: str, token: str) -> None:
        """Store a token in memory."""
        self._store[key] = token

    def retrieve_token(self, key: str) -> Optional[str]:
        """Retrieve a token from memory."""
        return self._store.get(key)

    def remove_token(self, key: str) -> None:
        """Remove a token from memory."""
        self._store.pop(key, None)


# TODO: Implement HttpOnlyCookieTokenStorage for production deployments.
# It will set/read tokens via httpOnly, secure, sameSite=strict cookies
# on the FastAPI Response/Request objects.
