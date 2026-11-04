"""
Core module for Assistive AI Platform
Contains shared utilities, configuration, authentication, and rate limiting.
"""

from .auth import create_access_token, get_current_user_id, get_ws_user_id, verify_token
from .config import Settings, get_settings
from .geometry import (
    AVG_HEIGHTS,
    DEFAULT_FOCAL_FACTOR,
    MIN_DISTANCE,
    estimate_distance,
    format_detection,
    get_direction,
)
from .rate_limit import rate_limiter

# Create a settings instance for backward compatibility
settings = get_settings()

__all__ = [
    'AVG_HEIGHTS',
    'DEFAULT_FOCAL_FACTOR',
    'MIN_DISTANCE',
    'Settings',
    'create_access_token',
    'estimate_distance',
    'format_detection',
    'get_current_user_id',
    'get_direction',
    'get_settings',
    'get_ws_user_id',
    'rate_limiter',
    'settings',
    'verify_token',
]