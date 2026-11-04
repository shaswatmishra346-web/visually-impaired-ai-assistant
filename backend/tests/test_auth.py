"""
Unit tests for authentication module.
"""
import pytest
import time
from unittest.mock import patch, MagicMock
from datetime import datetime, timedelta

from app.core.auth import (
    create_access_token,
    create_refresh_token,
    verify_token,
    generate_api_key,
    hash_api_key,
    verify_api_key,
    TokenManager,
)


class TestTokenCreation:
    """Tests for token creation functions."""

    def test_create_access_token(self):
        """Test access token creation."""
        data = {"sub": "user123", "role": "user"}
        token = create_access_token(data)

        assert isinstance(token, str)
        assert len(token) > 0

    def test_create_access_token_with_expiry(self):
        """Test access token creation with custom expiry."""
        data = {"sub": "user123"}
        expires_delta = timedelta(minutes=60)
        token = create_access_token(data, expires_delta=expires_delta)

        assert isinstance(token, str)
        payload = verify_token(token)
        assert payload is not None
        assert payload.get("sub") == "user123"
        assert payload.get("type") == "access"

    def test_create_refresh_token(self):
        """Test refresh token creation."""
        data = {"sub": "user123"}
        token = create_refresh_token(data)

        assert isinstance(token, str)
        payload = verify_token(token)
        assert payload is not None
        assert payload.get("sub") == "user123"
        assert payload.get("type") == "refresh"


class TestTokenVerification:
    """Tests for token verification."""

    def test_verify_valid_access_token(self):
        """Test verification of valid access token."""
        data = {"sub": "user123"}
        token = create_access_token(data)
        payload = verify_token(token)

        assert payload is not None
        assert payload.get("sub") == "user123"
        assert payload.get("type") == "access"

    def test_verify_valid_refresh_token(self):
        """Test verification of valid refresh token."""
        data = {"sub": "user123"}
        token = create_refresh_token(data)
        payload = verify_token(token)

        assert payload is not None
        assert payload.get("sub") == "user123"
        assert payload.get("type") == "refresh"

    def test_verify_invalid_token(self):
        """Test verification of invalid token returns None."""
        payload = verify_token("invalid.token.string")
        assert payload is None

    def test_verify_expired_token(self):
        """Test verification of expired token returns None."""
        # Create a token that's already expired
        data = {"sub": "user123"}
        expires_delta = timedelta(seconds=-1)  # Already expired
        token = create_access_token(data, expires_delta=expires_delta)

        # Give it a moment to ensure it's expired
        time.sleep(0.1)
        payload = verify_token(token)
        assert payload is None


class TestApiKey:
    """Tests for API key functions."""

    def test_generate_api_key(self):
        """Test API key generation."""
        key = generate_api_key()

        assert isinstance(key, str)
        assert key.startswith("aai_")
        assert len(key) > 10

    def test_hash_and_verify_api_key(self):
        """Test API key hashing and verification."""
        plain_key = "test_api_key_123"
        hashed_key = hash_api_key(plain_key)

        assert hashed_key != plain_key
        assert verify_api_key(plain_key, hashed_key) is True

    def test_verify_wrong_api_key(self):
        """Test verification fails for wrong key."""
        plain_key = "test_api_key_123"
        wrong_key = "wrong_key_456"
        hashed_key = hash_api_key(plain_key)

        assert verify_api_key(wrong_key, hashed_key) is False


class TestTokenManager:
    """Tests for TokenManager class."""

    def test_blacklist_and_check(self):
        """Test blacklisting a token and checking it."""
        manager = TokenManager()
        token = "test_token_123"
        expires_at = time.time() + 3600  # 1 hour from now

        manager.blacklist(token, expires_at)
        assert manager.is_blacklisted(token) is True

    def test_check_non_blacklisted(self):
        """Test checking a non-blacklisted token."""
        manager = TokenManager()
        assert manager.is_blacklisted("non_existent_token") is False

    def test_blacklist_expired_token(self):
        """Test blacklisting an already expired token."""
        manager = TokenManager()
        token = "expired_token"
        expires_at = time.time() - 100  # Already expired

        manager.blacklist(token, expires_at)
        assert manager.is_blacklisted(token) is False

    def test_cleanup_removes_expired(self):
        """Test cleanup removes expired entries."""
        manager = TokenManager()
        token = "to_expire"
        expires_at = time.time() + 0.1  # Expires very soon

        manager.blacklist(token, expires_at)
        assert manager.is_blacklisted(token) is True

        time.sleep(0.2)  # Wait for expiry
        assert manager.is_blacklisted(token) is False

    def test_blacklist_with_redis_fallback(self):
        """Test blacklist works with Redis fallback."""
        # The TokenManager should handle Redis unavailability gracefully
        manager = TokenManager()
        token = "redis_fallback_token"
        expires_at = time.time() + 3600

        # Should not raise even if Redis is unavailable
        manager.blacklist(token, expires_at)
        assert manager.is_blacklisted(token) is True