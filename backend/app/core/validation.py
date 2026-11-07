"""
Frame Validation Utilities
Centralized frame size and format validation to ensure consistency across the application.
"""

import base64
from typing import Optional

from fastapi import HTTPException, status

from .config import get_settings

settings = get_settings()

# Base64 encoding increases size by ~33% (4/3 ratio)
BASE64_OVERHEAD_RATIO = 4 / 3

# Maximum frame size in bytes (decoded)
MAX_FRAME_SIZE_BYTES = settings.max_frame_size_bytes

# Maximum frame size in bytes (base64 encoded)
MAX_FRAME_SIZE_BASE64 = int(MAX_FRAME_SIZE_BYTES * BASE64_OVERHEAD_RATIO)


def validate_frame_size_base64(frame_b64: str, max_size: Optional[int] = None) -> None:
    """
    Validate base64 encoded frame size.

    Args:
        frame_b64: Base64 encoded frame string
        max_size: Optional custom max size in bytes (decoded). Uses settings default if not provided.

    Raises:
        HTTPException: If frame size exceeds maximum allowed
    """
    max_allowed = max_size or MAX_FRAME_SIZE_BASE64

    if not frame_b64:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Frame data cannot be empty"
        )

    if len(frame_b64) > max_allowed:
        max_kb = (max_size or MAX_FRAME_SIZE_BYTES) // 1024
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Frame size exceeds maximum allowed ({max_kb}KB decoded). "
                   f"Please reduce image quality or resolution."
        )


def validate_frame_size_decoded(img_data: bytes, max_size: Optional[int] = None) -> None:
    """
    Validate decoded frame size.

    Args:
        img_data: Decoded image bytes
        max_size: Optional custom max size in bytes. Uses settings default if not provided.

    Raises:
        HTTPException: If frame size exceeds maximum allowed
    """
    max_allowed = max_size or MAX_FRAME_SIZE_BYTES

    if len(img_data) > max_allowed:
        max_kb = max_allowed // 1024
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Decoded frame size exceeds maximum allowed ({max_kb}KB)."
        )


def validate_base64_encoding(frame_b64: str) -> None:
    """
    Validate that a string is valid base64.

    Args:
        frame_b64: String to validate

    Raises:
        HTTPException: If string is not valid base64
    """
    try:
        base64.b64decode(frame_b64, validate=True)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid base64 encoding"
        )


def get_max_frame_size_kb() -> int:
    """Get maximum frame size in KB."""
    return MAX_FRAME_SIZE_BYTES // 1024


def get_max_frame_size_base64() -> int:
    """Get maximum frame size in bytes (base64 encoded)."""
    return MAX_FRAME_SIZE_BASE64