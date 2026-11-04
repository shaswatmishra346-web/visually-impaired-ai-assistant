"""
Pytest configuration and shared fixtures.
"""
import sys
import os

# Add the backend directory to Python path
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, backend_dir)

import pytest
from unittest.mock import MagicMock


@pytest.fixture
def mock_settings():
    """Provide a mock settings object for testing."""
    from app.core.config import Settings
    return Settings(
        rate_limit_enabled=False,
        secret_key="test_secret_key_that_is_long_enough_for_testing",
        environment="development",
        allowed_origins=["*"],
    )


@pytest.fixture
def mock_redis():
    """Provide a mock Redis client."""
    return MagicMock()


@pytest.fixture(autouse=True)
def reset_singletons():
    """Reset singleton instances between tests."""
    # Reset any module-level singletons
    import app.services.object_detection_service as obj_det
    import app.services.ocr_service as ocr_svc
    import app.services.vlm_service as vlm_svc
    import app.services.tts_service as tts_svc
    import app.models.onnx_model as onnx_model

    obj_det._detection_service = None
    ocr_svc._ocr_service = None
    vlm_svc._vlm_service = None
    tts_svc._tts_service = None
    onnx_model._detector_instance = None

    yield

    # Cleanup after test
    obj_det._detection_service = None
    ocr_svc._ocr_service = None
    vlm_svc._vlm_service = None
    tts_svc._tts_service = None
    onnx_model._detector_instance = None