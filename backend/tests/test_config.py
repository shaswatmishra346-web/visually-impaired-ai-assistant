"""
Unit tests for configuration module.
"""
import os
from unittest.mock import patch

import pytest
from app.core.config import Settings, get_settings


class TestSettings:
    """Tests for Settings class."""

    def test_default_values(self):
        """Test default configuration values."""
        settings = Settings()

        assert settings.app_name == "Assistive AI Platform"
        assert settings.app_version == "1.0.0"
        assert settings.debug is False
        assert settings.environment == "development"
        assert settings.host == "0.0.0.0"
        assert settings.port == 8000
        assert settings.workers == 1

    def test_rate_limit_defaults(self):
        """Test rate limit default settings."""
        settings = Settings()

        assert settings.rate_limit_enabled is False  # Default is disabled
        assert settings.rate_limit_requests == 60
        assert settings.rate_limit_window_seconds == 60
        assert settings.rate_limit_burst == 10

    def test_frame_validation_defaults(self):
        """Test frame validation defaults."""
        settings = Settings()

        assert settings.max_frame_size_bytes == 500 * 1024  # 500KB
        assert settings.allowed_frame_formats == ["jpeg", "jpg", "png"]
        assert settings.max_frame_dimension == 1920

    def test_redis_defaults(self):
        """Test Redis default settings."""
        settings = Settings()

        assert settings.redis_host == "localhost"
        assert settings.redis_port == 6379
        assert settings.redis_db == 0
        assert settings.redis_password == ""  # Empty string from .env
        assert settings.redis_ssl is False
        assert settings.redis_default_ttl == 300

    def test_model_paths_defaults(self):
        """Test model path defaults."""
        settings = Settings()

        assert settings.model_base_path == "/app/models"
        assert settings.yolo_model_path == "yolov8n.onnx"
        assert settings.yolo_model_full_path.endswith("yolov8n.onnx")
        assert settings.ocr_languages == ["en"]
        assert settings.ocr_gpu is False
        assert settings.vlm_model_name == "Salesforce/blip-image-captioning-base"

    def test_tts_defaults(self):
        """Test TTS defaults."""
        settings = Settings()

        assert settings.tts_rate == 200
        assert settings.tts_volume == 0.9

    def test_cors_defaults(self):
        """Test CORS defaults."""
        settings = Settings()

        assert "http://localhost:3000" in settings.allowed_origins
        assert "http://127.0.0.1:3000" in settings.allowed_origins
        assert "GET" in settings.allowed_methods
        assert "POST" in settings.allowed_methods
        assert "Authorization" in settings.allowed_headers
        assert "Content-Type" in settings.allowed_headers


class TestSettingsValidation:
    """Tests for settings validation."""

    def test_secret_key_validator_production(self):
        """Test secret key validation in production."""
        with patch.dict(os.environ, {"ENVIRONMENT": "production"}), pytest.raises(
            ValueError, match="SECRET_KEY must be at least 32 characters"
        ):
            Settings(secret_key="short")

    def test_secret_key_validator_development(self):
        """Test secret key validation enforces minimum length in all environments."""
        with patch.dict(os.environ, {"ENVIRONMENT": "development"}), pytest.raises(
            ValueError, match="SECRET_KEY must be at least 32 characters"
        ):
            Settings(secret_key="short")

    def test_allowed_origins_validator_production(self):
        """Test CORS origins validation in production."""
        with patch.dict(os.environ, {"ENVIRONMENT": "production"}), pytest.raises(
            ValueError, match="Wildcard CORS origin not allowed"
        ):
            Settings(allowed_origins=["*"])

    def test_allowed_origins_validator_development(self):
        """Test CORS origins allows wildcard in development."""
        with patch.dict(os.environ, {"ENVIRONMENT": "development"}):
            settings = Settings(allowed_origins=["*"])
            assert "*" in settings.allowed_origins

    def test_environment_validation(self):
        """Test environment must be one of allowed values."""
        with pytest.raises(ValueError):
            Settings(environment="invalid")

        # Valid environments
        for env in ["development", "staging", "production"]:
            settings = Settings(environment=env)
            assert settings.environment == env

    def test_log_level_validation(self):
        """Test log level validation."""
        with pytest.raises(ValueError):
            Settings(log_level="INVALID")

        for level in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]:
            settings = Settings(log_level=level)
            assert settings.log_level == level


class TestGetSettings:
    """Tests for get_settings function."""

    def test_get_settings_returns_settings(self):
        """Test get_settings returns a Settings instance."""
        settings = get_settings()
        assert isinstance(settings, Settings)

    def test_get_settings_cached(self):
        """Test get_settings returns cached instance."""
        settings1 = get_settings()
        settings2 = get_settings()
        assert settings1 is settings2  # Same instance due to lru_cache