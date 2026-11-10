"""
Redis Service
Handles state management and caching for the Assistive AI Platform
"""

import json
import logging
import threading
import time
from collections.abc import Callable
from typing import Any, TypeVar

import redis
from redis.connection import ConnectionPool

logger = logging.getLogger(__name__)

T = TypeVar('T')


class RedisService:
    """Service for Redis-based state management and caching with connection pooling and retry logic"""

    def __init__(self, host: str = 'localhost', port: int = 6379,
                 db: int = 0, password: str | None = None,
                 default_ttl: int = 300,
                 max_retries: int = 3,
                 retry_delay: float = 0.5,
                 pool_size: int = 10):
        """
        Initialize the Redis service

        Args:
            host: Redis server host
            port: Redis server port
            db: Redis database number
            password: Redis password (if required)
            default_ttl: Default time-to-live for cached items in seconds
            max_retries: Maximum number of connection retries
            retry_delay: Delay between retries in seconds
            pool_size: Connection pool size
        """
        self.host = host
        self.port = port
        self.db = db
        self.password = password
        self.default_ttl = default_ttl
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.pool_size = pool_size

        self._pool: ConnectionPool | None = None
        self.client: redis.Redis | None = None
        self.is_connected = False
        self._connection_lock = threading.Lock()

        # Key prefixes for different types of data
        self.KEY_PREFIX_FRAME_HASH = "frame_hash:"
        self.KEY_PREFIX_INFERENCE_RESULT = "inference:"
        self.KEY_PREFIX_OCR_RESULT = "ocr:"
        self.KEY_PREFIX_VLM_RESULT = "vlm:"
        self.KEY_PREFIX_SESSION_STATE = "session:"

        # Connect to Redis
        self._connect()

    def _connect(self):
        """Establish connection to Redis server with connection pooling"""
        with self._connection_lock:
            try:
                # Create connection pool
                self._pool = ConnectionPool(
                    host=self.host,
                    port=self.port,
                    db=self.db,
                    password=self.password,
                    decode_responses=True,
                    socket_connect_timeout=5,
                    socket_timeout=5,
                    retry_on_timeout=True,
                    max_connections=self.pool_size,
                    health_check_interval=30
                )

                self.client = redis.Redis(connection_pool=self._pool)

                # Test connection
                self.client.ping()
                self.is_connected = True
                logger.info(f"Connected to Redis at {self.host}:{self.port} with pool size {self.pool_size}")

            except Exception as e:
                logger.error(f"Failed to connect to Redis: {e}")
                self.is_connected = False
                self.client = None
                self._pool = None

    def _reconnect(self) -> bool:
        """Attempt to reconnect to Redis"""
        logger.info("Attempting to reconnect to Redis...")
        self._connect()
        return self.is_connected

    def _execute_with_retry(self, operation: Callable[[], T]) -> T:
        """
        Execute a Redis operation with retry logic.

        Args:
            operation: Callable that performs the Redis operation

        Returns:
            Result of the operation

        Raises:
            Exception: If all retries fail
        """
        last_exception = None

        for attempt in range(self.max_retries + 1):
            try:
                if (not self.is_connected or self.client is None) and not self._reconnect():
                    raise redis.ConnectionError("Unable to establish Redis connection")

                return operation()

            except (redis.ConnectionError, redis.TimeoutError, redis.RedisError) as e:
                last_exception = e
                logger.warning(f"Redis operation failed (attempt {attempt + 1}/{self.max_retries + 1}): {e}")

                if attempt < self.max_retries:
                    # Mark as disconnected to force reconnect on next attempt
                    self.is_connected = False
                    time.sleep(self.retry_delay * (attempt + 1))  # Exponential backoff
                else:
                    logger.error(f"Redis operation failed after {self.max_retries + 1} attempts")

        raise last_exception

    def _get_key(self, prefix: str, identifier: str) -> str:
        """Generate a full key with prefix"""
        return f"{prefix}{identifier}"

    def set_frame_hash(self, frame_hash: str, ttl: int | None = None) -> bool:
        """
        Store a frame hash to prevent duplicate processing

        Args:
            frame_hash: Hash of the frame
            ttl: Time-to-live in seconds (uses default if None)

        Returns:
            True if successful, False otherwise
        """
        def _op():
            key = self._get_key(self.KEY_PREFIX_FRAME_HASH, frame_hash)
            ttl_val = ttl or self.default_ttl
            return self.client.setex(key, ttl_val, "1")

        try:
            return self._execute_with_retry(_op)
        except Exception as e:
            logger.error(f"Error setting frame hash: {e}")
            return False

    def get_frame_hash(self, frame_hash: str) -> bool:
        """
        Check if a frame hash exists (indicating recent processing)

        Args:
            frame_hash: Hash of the frame to check

        Returns:
            True if frame was recently processed, False otherwise
        """
        def _op():
            key = self._get_key(self.KEY_PREFIX_FRAME_HASH, frame_hash)
            return self.client.exists(key) > 0

        try:
            return self._execute_with_retry(_op)
        except Exception as e:
            logger.error(f"Error checking frame hash: {e}")
            return False

    def set_inference_result(self, frame_hash: str, result: dict[str, Any],
                           ttl: int | None = None) -> bool:
        """
        Store inference (object detection) result for a frame

        Args:
            frame_hash: Hash of the frame
            result: Inference result dictionary
            ttl: Time-to-live in seconds (uses default if None)

        Returns:
            True if successful, False otherwise
        """
        def _op():
            key = self._get_key(self.KEY_PREFIX_INFERENCE_RESULT, frame_hash)
            ttl_val = ttl or self.default_ttl
            value = json.dumps(result)
            return self.client.setex(key, ttl_val, value)

        try:
            return self._execute_with_retry(_op)
        except Exception as e:
            logger.error(f"Error setting inference result: {e}")
            return False

    def get_inference_result(self, frame_hash: str) -> dict[str, Any] | None:
        """
        Get inference result for a frame hash

        Args:
            frame_hash: Hash of the frame

        Returns:
            Inference result dictionary or None if not found/expired
        """
        def _op():
            key = self._get_key(self.KEY_PREFIX_INFERENCE_RESULT, frame_hash)
            value = self.client.get(key)
            if value is None:
                return None
            return json.loads(value)

        try:
            return self._execute_with_retry(_op)
        except Exception as e:
            logger.error(f"Error getting inference result: {e}")
            return None

    def set_ocr_result(self, frame_hash: str, result: dict[str, Any],
                      ttl: int | None = None) -> bool:
        """
        Store OCR result for a frame

        Args:
            frame_hash: Hash of the frame
            result: OCR result dictionary
            ttl: Time-to-live in seconds (uses default if None)

        Returns:
            True if successful, False otherwise
        """
        def _op():
            key = self._get_key(self.KEY_PREFIX_OCR_RESULT, frame_hash)
            ttl_val = ttl or self.default_ttl
            value = json.dumps(result)
            return self.client.setex(key, ttl_val, value)

        try:
            return self._execute_with_retry(_op)
        except Exception as e:
            logger.error(f"Error setting OCR result: {e}")
            return False

    def get_ocr_result(self, frame_hash: str) -> dict[str, Any] | None:
        """
        Get OCR result for a frame hash

        Args:
            frame_hash: Hash of the frame

        Returns:
            OCR result dictionary or None if not found/expired
        """
        def _op():
            key = self._get_key(self.KEY_PREFIX_OCR_RESULT, frame_hash)
            value = self.client.get(key)
            if value is None:
                return None
            return json.loads(value)

        try:
            return self._execute_with_retry(_op)
        except Exception as e:
            logger.error(f"Error getting OCR result: {e}")
            return None

    def set_vlm_result(self, frame_hash: str, result: dict[str, Any],
                      ttl: int | None = None) -> bool:
        """
        Store VLM (Vision-Language Model) result for a frame

        Args:
            frame_hash: Hash of the frame
            result: VLM result dictionary
            ttl: Time-to-live in seconds (uses default if None)

        Returns:
            True if successful, False otherwise
        """
        def _op():
            key = self._get_key(self.KEY_PREFIX_VLM_RESULT, frame_hash)
            ttl_val = ttl or self.default_ttl
            value = json.dumps(result)
            return self.client.setex(key, ttl_val, value)

        try:
            return self._execute_with_retry(_op)
        except Exception as e:
            logger.error(f"Error setting VLM result: {e}")
            return False

    def get_vlm_result(self, frame_hash: str) -> dict[str, Any] | None:
        """
        Get VLM result for a frame hash

        Args:
            frame_hash: Hash of the frame

        Returns:
            VLM result dictionary or None if not found/expired
        """
        def _op():
            key = self._get_key(self.KEY_PREFIX_VLM_RESULT, frame_hash)
            value = self.client.get(key)
            if value is None:
                return None
            return json.loads(value)

        try:
            return self._execute_with_retry(_op)
        except Exception as e:
            logger.error(f"Error getting VLM result: {e}")
            return None

    def set_session_state(self, session_id: str, state: dict[str, Any],
                         ttl: int | None = None) -> bool:
        """
        Store session state data

        Args:
            session_id: Unique session identifier
            state: Session state dictionary
            ttl: Time-to-live in seconds (uses default if None)

        Returns:
            True if successful, False otherwise
        """
        def _op():
            key = self._get_key(self.KEY_PREFIX_SESSION_STATE, session_id)
            ttl_val = ttl or self.default_ttl
            value = json.dumps(state)
            return self.client.setex(key, ttl_val, value)

        try:
            return self._execute_with_retry(_op)
        except Exception as e:
            logger.error(f"Error setting session state: {e}")
            return False

    def get_session_state(self, session_id: str) -> dict[str, Any] | None:
        """
        Get session state data

        Args:
            session_id: Unique session identifier

        Returns:
            Session state dictionary or None if not found/expired
        """
        def _op():
            key = self._get_key(self.KEY_PREFIX_SESSION_STATE, session_id)
            value = self.client.get(key)
            if value is None:
                return None
            return json.loads(value)

        try:
            return self._execute_with_retry(_op)
        except Exception as e:
            logger.error(f"Error getting session state: {e}")
            return None

    def delete_key(self, key: str) -> bool:
        """
        Delete a key from Redis

        Args:
            key: Key to delete

        Returns:
            True if successful, False otherwise
        """
        def _op():
            return self.client.delete(key) > 0

        try:
            return self._execute_with_retry(_op)
        except Exception as e:
            logger.error(f"Error deleting key: {e}")
            return False

    def flush_all(self) -> bool:
        """
        Flush all data from the current database (use with caution)

        Returns:
            True if successful, False otherwise
        """
        def _op():
            self.client.flushdb()
            logger.warning("Redis database flushed")
            return True

        try:
            return self._execute_with_retry(_op)
        except Exception as e:
            logger.error(f"Error flushing Redis database: {e}")
            return False

    def get_info(self) -> dict[str, Any]:
        """
        Get Redis server information and statistics

        Returns:
            Dictionary with Redis info or empty dict if not connected
        """
        def _op():
            info = self.client.info()
            return dict(info)

        try:
            return self._execute_with_retry(_op)
        except Exception as e:
            logger.error(f"Error getting Redis info: {e}")
            return {}

    def ping(self) -> bool:
        """
        Ping the Redis server to check connection

        Returns:
            True if connected and responsive, False otherwise
        """
        def _op():
            return self.client.ping()

        try:
            return self._execute_with_retry(_op)
        except Exception as e:
            logger.error(f"Error pinging Redis: {e}")
            self.is_connected = False
            return False


# Singleton instance for reuse with thread safety
_redis_service = None
_redis_service_lock = threading.Lock()


def get_redis_service(host: str = 'localhost', port: int = 6379,
                     db: int = 0, password: str | None = None,
                     default_ttl: int = 300) -> RedisService:
    """
    Get or create the singleton Redis service instance

    Args:
        host: Redis server host
        port: Redis server port
        db: Redis database number
        password: Redis password (if required)
        default_ttl: Default time-to-live for cached items in seconds

    Returns:
        RedisService instance
    """
    global _redis_service
    if _redis_service is None:
        with _redis_service_lock:
            if _redis_service is None:  # Double-checked locking
                _redis_service = RedisService(host, port, db, password, default_ttl)
    return _redis_service