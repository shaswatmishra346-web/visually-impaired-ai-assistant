"""
Core module for Assistive AI Platform
Contains shared utilities, configuration, authentication, and rate limiting.
"""

from .geometry import (
    estimate_distance,
    get_direction,
    format_detection,
    AVG_HEIGHTS,
    DEFAULT_FOCAL_FACTOR,
    MIN_DISTANCE
)

from .config import get_settings, Settings
from .auth import get_current_user_id, get_ws_user_id, create_access_token, verify_token
from .rate_limit import rate_limiter

# Create a settings instance for backward compatibility
settings = get_settings()

__all__ = [
    'estimate_distance',
    'get_direction',
    'format_detection',
    'AVG_HEIGHTS',
    'DEFAULT_FOCAL_FACTOR',
    'MIN_DISTANCE',
    'settings',
    'get_settings',
    'Settings',
    'get_current_user_id',
    'get_ws_user_id',
    'create_access_token',
    'verify_token',
    'rate_limiter',
]