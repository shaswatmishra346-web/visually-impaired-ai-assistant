"""
Configuration Management
Centralized configuration using environment variables with validation.
"""
import os
from functools import lru_cache

from pydantic import Field, validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    app_name: str = "Assistive AI Platform"
    app_version: str = "1.0.0"
    debug: bool = False
    environment: str = Field(default="development", pattern="^(development|staging|production)$")

    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 1

    # Security
    secret_key: str = Field(
        default="",
        description="Must be set via SECRET_KEY env var (generate: openssl rand -hex 32)"
    )
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # CORS
    allowed_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000", "http://127.0.0.1:3000"])
    allowed_methods: list[str] = Field(default_factory=lambda: ["GET", "POST"])
    allowed_headers: list[str] = Field(default_factory=lambda: ["Authorization", "Content-Type"])

    # Rate Limiting
    rate_limit_enabled: bool = False
    rate_limit_requests: int = 60
    rate_limit_window_seconds: int = 60
    rate_limit_burst: int = 10

    # WebSocket
    ws_heartbeat_interval: int = 30
    ws_max_connections: int = 100
    ws_max_message_size: int = 10 * 1024 * 1024  # 10MB

    # Frame Validation
    max_frame_size_bytes: int = 500 * 1024  # 500KB
    allowed_frame_formats: list[str] = Field(default_factory=lambda: ["jpeg", "jpg", "png"])
    max_frame_dimension: int = 1920

    # Redis
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: str | None = None
    redis_ssl: bool = False
    redis_default_ttl: int = 300

    # Model Paths
    model_base_path: str = Field(default="/app/models")
    yolo_model_path: str = "yolov8n.onnx"
    ocr_languages: list[str] = Field(default_factory=lambda: ["en"])
    ocr_gpu: bool = False
    vlm_model_name: str = "Salesforce/blip-image-captioning-base"
    vlm_local_model_path: str | None = None  # Optional local path for offline use
    vlm_load_timeout: int = 120  # Timeout in seconds for VLM model loading

    @property
    def yolo_model_full_path(self) -> str:
        """Get absolute path to YOLO model.

        Uses absolute path from model_base_path (default /app/models in container,
        configurable via MODEL_BASE_PATH env var for local dev).
        Falls back to local development path if the configured path doesn't exist.
        """
        import os
        base = self.model_base_path

        # First try the configured path
        candidate = os.path.normpath(os.path.join(base, self.yolo_model_path))
        if os.path.exists(candidate):
            return candidate

        # If configured path doesn't exist, try relative to project root
        # This handles local development when MODEL_BASE_PATH is set to Docker path
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        local_base = os.path.join(project_root, base.lstrip('/'))
        candidate = os.path.normpath(os.path.join(local_base, self.yolo_model_path))
        if os.path.exists(candidate):
            return candidate

        # Last resort: check common local model locations
        local_model_dir = os.path.join(project_root, "backend", "app", "models")
        candidate = os.path.normpath(os.path.join(local_model_dir, self.yolo_model_path))
        if os.path.exists(candidate):
            return candidate

        # Return the original candidate even if it doesn't exist
        # (will be handled gracefully at runtime with proper error message)
        return os.path.normpath(os.path.join(base, self.yolo_model_path))

    # TTS
    tts_rate: int = 200
    tts_volume: float = 0.9

    # Logging
    log_level: str = Field(default="INFO", pattern="^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$")
    log_format: str = "json"

    # Monitoring
    enable_metrics: bool = True
    metrics_port: int = 9090

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    @validator("allowed_origins")
    def validate_origins(cls, v):
        if "*" in v and os.getenv("ENVIRONMENT") == "production":
            raise ValueError("Wildcard CORS origin not allowed in production")
        return v

    @validator("secret_key")
    def validate_secret_key(cls, v):
        if not v:
            raise ValueError(
                "SECRET_KEY is required. Generate one with: openssl rand -hex 32"
            )
        if len(v) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters")

        # Entropy check - reject obvious patterns
        import re
        if re.match(r'^(.)\1+$', v):  # All same char
            raise ValueError("SECRET_KEY appears to be a weak/repeated value")
        if v.lower() in ("changeme", "secret", "default", "test", "dev", "local"):
            raise ValueError("SECRET_KEY appears to be a default/weak value. Use a strong random key.")

        return v


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()