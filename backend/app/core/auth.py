"""
Authentication Module
JWT-based authentication for WebSocket connections and API endpoints.
"""
import secrets
import time
from datetime import UTC, datetime, timedelta
from typing import Any

import redis
from fastapi import HTTPException, Query, WebSocket, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from passlib.context import CryptContext

from .config import get_settings

settings = get_settings()

# Password hashing for user passwords (bcrypt)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# API key hashing (SHA-256, no length limit)
api_key_context = CryptContext(schemes=["sha256_crypt"], deprecated="auto")

# Security scheme for HTTP endpoints
security = HTTPBearer(auto_error=False)


def create_access_token(data: dict[str, Any], expires_delta: timedelta | None = None) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt


def create_refresh_token(data: dict[str, Any]) -> str:
    """Create a JWT refresh token."""
    to_encode = data.copy()
    expire = datetime.now(UTC) + timedelta(days=settings.refresh_token_expire_days)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt


def verify_token(token: str) -> dict[str, Any] | None:
    """Verify and decode a JWT token."""
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        return payload
    except JWTError:
        return None


def get_current_user_id(
    credentials: HTTPAuthorizationCredentials | None = None,
) -> str:
    """Extract user ID from access token (for HTTP endpoints)."""
    if credentials is None:
        credentials = security()
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = verify_token(credentials.credentials)
    if not payload or payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Check if token is blacklisted
    if token_manager.is_blacklisted(credentials.credentials):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has been revoked",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user_id


async def get_ws_user_id(
    websocket: WebSocket,
    token: str = Query(...),
) -> str:
    """
    Extract user ID from WebSocket query parameter token.
    Token should be passed as ?token=<jwt> in WebSocket URL.
    """
    payload = verify_token(token)
    if not payload or payload.get("type") != "access":
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="Invalid or expired token")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    user_id = payload.get("sub")
    if not user_id:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="Invalid token payload")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )

    # Check if token is blacklisted
    if token_manager.is_blacklisted(token):
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="Token has been revoked")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has been revoked",
        )

    return user_id


def generate_api_key() -> str:
    """Generate a secure API key for device/client registration."""
    return f"aai_{secrets.token_urlsafe(32)}"


def hash_api_key(api_key: str) -> str:
    """Hash an API key for storage using SHA-256 (no length limit)."""
    return api_key_context.hash(api_key)


def verify_api_key(plain_key: str, hashed_key: str) -> bool:
    """Verify an API key against its hash."""
    return api_key_context.verify(plain_key, hashed_key)


class TokenManager:
    """Manage token blacklisting for logout/revocation using Redis."""

    def __init__(self):
        self._redis_client = None
        self._init_redis()
        # Fallback in-memory store for when Redis is unavailable
        self._memory_blacklist: dict[str, float] = {}

    def _init_redis(self):
        """Initialize Redis connection if available."""
        try:
            import redis
            self._redis_client = redis.Redis(
                host=settings.redis_host,
                port=settings.redis_port,
                db=settings.redis_db,
                password=settings.redis_password,
                decode_responses=True,
                socket_connect_timeout=2,
                socket_timeout=2,
            )
            self._redis_client.ping()
            logger.info("Redis connection established for token blacklist")
        except redis.RedisError as e:
            logger.warning(f"Redis not available for token blacklist, using in-memory fallback: {e}")
            self._redis_client = None

    def _get_redis_key(self, token: str) -> str:
        return f"token_blacklist:{token}"

    def blacklist(self, token: str, expires_at: float):
        """Add token to blacklist."""
        # Calculate TTL from expires_at
        ttl = int(expires_at - time.time())
        if ttl <= 0:
            # For very short expiries, still add to memory with 1 second TTL
            ttl = 1

        if self._redis_client:
            try:
                key = self._get_redis_key(token)
                self._redis_client.setex(key, ttl, "1")
                return
            except redis.RedisError as e:
                logger.warning(f"Redis error during blacklist, falling back to memory: {e}")

        # Fallback to memory
        self._memory_blacklist[token] = expires_at
        self._cleanup_memory()

    def is_blacklisted(self, token: str) -> bool:
        """Check if token is blacklisted."""
        # Always check memory first (handles expired entries cleanup)
        self._cleanup_memory()
        if token in self._memory_blacklist:
            return True

        if self._redis_client:
            try:
                key = self._get_redis_key(token)
                return self._redis_client.exists(key) > 0
            except redis.RedisError as e:
                logger.warning(f"Redis error during blacklist check, falling back to memory: {e}")

        return False

    def _cleanup_memory(self):
        """Remove expired entries from memory store."""
        now = time.time()
        self._memory_blacklist = {k: v for k, v in self._memory_blacklist.items() if v > now}


# Import logger after class definition to avoid circular import
import logging

logger = logging.getLogger(__name__)

token_manager = TokenManager()