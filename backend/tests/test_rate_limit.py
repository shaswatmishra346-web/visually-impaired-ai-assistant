"""
Unit tests for rate limiting module.
"""
import pytest
import time
from unittest.mock import patch, MagicMock, AsyncMock

from app.core.rate_limit import (
    RateLimiter,
    RateLimitMiddleware,
    get_client_identifier,
)
from app.core.config import Settings


class TestRateLimiter:
    """Tests for RateLimiter class."""

    @pytest.fixture
    def settings(self):
        """Create test settings."""
        return Settings(
            rate_limit_enabled=True,
            rate_limit_requests=10,
            rate_limit_window_seconds=60,
            rate_limit_burst=5,
            redis_host="localhost",
            redis_port=6379,
        )

    @pytest.fixture
    def rate_limiter(self, settings):
        """Create a RateLimiter instance with test settings."""
        with patch('app.core.rate_limit.get_settings', return_value=settings):
            limiter = RateLimiter()
            # Force in-memory mode by not initializing Redis
            limiter._redis_client = None
            return limiter

    @pytest.mark.asyncio
    async def test_check_rate_limit_allowed(self, rate_limiter):
        """Test rate limit allows requests within limit."""
        allowed, headers = await rate_limiter.check_rate_limit("test_client")
        assert allowed is True
        assert "X-RateLimit-Limit" in headers
        assert "X-RateLimit-Remaining" in headers

    @pytest.mark.asyncio
    async def test_check_rate_limit_exceeded(self, rate_limiter):
        """Test rate limit blocks requests over limit."""
        identifier = "test_client_exceeded"

        # Use up all tokens (burst = 5)
        for _ in range(5):
            allowed, _ = await rate_limiter.check_rate_limit(identifier)
            assert allowed is True

        # Next request should be denied
        allowed, headers = await rate_limiter.check_rate_limit(identifier)
        assert allowed is False
        assert headers["X-RateLimit-Remaining"] == "0"

    @pytest.mark.asyncio
    async def test_check_rate_limit_different_clients(self, rate_limiter):
        """Test rate limits are per-client."""
        # Use up tokens for client A
        for _ in range(5):
            await rate_limiter.check_rate_limit("client_a")

        # Client B should still have tokens
        allowed, _ = await rate_limiter.check_rate_limit("client_b")
        assert allowed is True

    @pytest.mark.asyncio
    async def test_check_rate_limit_disabled(self, settings):
        """Test rate limiting returns allowed when disabled."""
        settings.rate_limit_enabled = False
        with patch('app.core.rate_limit.get_settings', return_value=settings):
            limiter = RateLimiter()
            limiter._redis_client = None

            allowed, headers = await limiter.check_rate_limit("test_client")
            assert allowed is True
            assert headers == {}

    @pytest.mark.asyncio
    async def test_token_refill_over_time(self, rate_limiter):
        """Test tokens refill over time."""
        identifier = "test_refill"

        # Use up all tokens
        for _ in range(5):
            await rate_limiter.check_rate_limit(identifier)

        # Should be denied now
        allowed, _ = await rate_limiter.check_rate_limit(identifier)
        assert allowed is False

        # Manually advance time in the memory store
        key = rate_limiter._get_redis_key(identifier)
        rate_limiter._memory_store[key] = (time.time() - 120, 0)  # 2 minutes ago, 0 tokens

        # Should have refilled some tokens (10 req/min * 2 min = 20, capped at burst=5)
        allowed, _ = await rate_limiter.check_rate_limit(identifier)
        assert allowed is True

    def test_memory_cleanup(self, rate_limiter):
        """Test memory store cleanup removes old entries."""
        # Add many entries
        now = time.time()
        for i in range(100):
            key = f"old_client_{i}"
            rate_limiter._memory_store[key] = (now - 7200, 5)  # 2 hours old

        # Add a new entry
        rate_limiter._memory_store["new_client"] = (now, 5)

        # Trigger cleanup
        rate_limiter._cleanup_memory(now)

        # Old entries should be removed, new should remain
        assert len(rate_limiter._memory_store) == 1
        assert "new_client" in rate_limiter._memory_store


class TestGetClientIdentifier:
    """Tests for get_client_identifier function."""

    def test_get_client_identifier_basic(self):
        """Test basic client identifier extraction."""
        mock_request = MagicMock()
        mock_request.client.host = "192.168.1.1"
        mock_request.headers = {}

        identifier = get_client_identifier(mock_request)
        assert identifier == "192.168.1.1"

    def test_get_client_identifier_with_forwarded(self):
        """Test client identifier with X-Forwarded-For header."""
        mock_request = MagicMock()
        mock_request.client.host = "192.168.1.1"
        mock_request.headers = {"X-Forwarded-For": "10.0.0.1, 10.0.0.2"}

        identifier = get_client_identifier(mock_request)
        assert identifier == "10.0.0.1"

    def test_get_client_identifier_no_client(self):
        """Test client identifier when no client info."""
        mock_request = MagicMock()
        mock_request.client = None
        mock_request.headers = {}

        identifier = get_client_identifier(mock_request)
        assert identifier == "unknown"