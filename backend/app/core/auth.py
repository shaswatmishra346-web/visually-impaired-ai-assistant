"""
Authentication Module
JWT-based authentication for WebSocket connections and API endpoints.
"""
import secrets
import threading
import time
from datetime import UTC, datetime, timedelta
from typing import Annotated, Any

import redis
from fastapi import Depends, HTTPException, Query, WebSocket, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from passlib.context import CryptContext

from .config import get_settings

settings = get_settings()

# Global token manager instance for lifespan shutdown
token_manager: "TokenManager | None" = None

# Password hashing for user passwords (bcrypt)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# API key hashing (SHA-256, no length limit)
api_key_context = CryptContext(schemes=["sha256_crypt"], deprecated="auto")

# Security scheme for HTTP endpoints
security = HTTPBearer(auto_error=False)


async def get_optional_credentials(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(security)] = None,
) -> HTTPAuthorizationCredentials | None:
    """Optional credentials dependency - returns None if not provided."""
    return credentials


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
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(get_optional_credentials)] = None,
) -> str:
    """Extract user ID from access token (for HTTP endpoints)."""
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

    # Cleanup interval in seconds (default: 5 minutes)
    CLEANUP_INTERVAL = 300

    def __init__(self):
        self._redis_client = None
        self._init_redis()
        # Fallback in-memory store for when Redis is unavailable
        self._memory_blacklist: dict[str, float] = {}
        self._cleanup_lock = threading.Lock()
        self._cleanup_thread: threading.Thread | None = None
        self._stop_cleanup = threading.Event()
        self._start_cleanup_thread()

    def _start_cleanup_thread(self):
        """Start the background cleanup thread."""
        self._cleanup_thread = threading.Thread(target=self._cleanup_worker, daemon=True)
        self._cleanup_thread.start()
        logger.debug("Token blacklist cleanup thread started")

    def _cleanup_worker(self):
        """Background worker that periodically cleans up expired tokens."""
        while not self._stop_cleanup.is_set():
            # Wait for the cleanup interval or until stop is requested
            self._stop_cleanup.wait(timeout=self.CLEANUP_INTERVAL)
            if not self._stop_cleanup.is_set():
                self._cleanup_memory()

    def stop_cleanup(self):
        """Stop the cleanup thread (for testing/shutdown)."""
        self._stop_cleanup.set()
        if self._cleanup_thread and self._cleanup_thread.is_alive():
            self._cleanup_thread.join(timeout=2.0)

    def __del__(self):
        """Ensure cleanup thread is stopped on garbage collection."""
        self.stop_cleanup()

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
        """Add token to blacklist atomically."""
        ttl = max(1, int(expires_at - time.time()))

        if self._redis_client:
            try:
                key = self._get_redis_key(token)
                # SET with NX (only if not exists) + EX (expiry) - atomic
                self._redis_client.set(key, "1", ex=ttl, nx=True)
                return
            except redis.RedisError as e:
                logger.warning(f"Redis error during blacklist: {e}")

        # Fallback to memory
        with self._cleanup_lock:
            self._memory_blacklist[token] = expires_at

    def is_blacklisted(self, token: str) -> bool:
        """Check if token is blacklisted. Thread-safe with lock held for entire check."""
        now = time.time()

        # Check memory store WITH lock held
        with self._cleanup_lock:
            if token in self._memory_blacklist:
                expires_at = self._memory_blacklist[token]
                if expires_at <= now:
                    self._memory_blacklist.pop(token, None)
                    # Fall through to Redis check (may have been added there too)
                else:
                    return True

        # Redis check (outside lock to avoid blocking)
        if self._redis_client:
            try:
                key = self._get_redis_key(token)
                # Atomic check in Redis
                return self._redis_client.exists(key) > 0
            except redis.RedisError as e:
                logger.warning(f"Redis error during blacklist check: {e}")

        return False

    def _cleanup_memory(self):
        """Remove expired entries from memory store."""
        now = time.time()
        with self._cleanup_lock:
            self._memory_blacklist = {k: v for k, v in self._memory_blacklist.items() if v > now}


# Import logger after class definition to avoid circular import
import logging

logger = logging.getLogger(__name__)

# Create global token manager instance
token_manager = TokenManager()