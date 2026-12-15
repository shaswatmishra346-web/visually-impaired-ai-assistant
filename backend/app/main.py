"""
Main application entry point for the Assistive AI Platform.

This file initializes the FastAPI application, configures middleware,
and includes all API routers.
"""

import json
import logging
import os
import re
from contextlib import asynccontextmanager
from typing import Callable

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

from .api import inference, ocr, tts, vlm, websocket
from .api.websocket import INFERENCE_EXECUTOR
from .core.auth import token_manager
from .core.config import get_settings
from .core.rate_limit import RateLimitMiddleware
from .core.request_id import RequestIDMiddleware
from .core.structured_logging import setup_structured_logging
from .core.validation import get_max_frame_size_base64
from .core.metrics import metrics_endpoint, init_app_info
from .services.object_detection_service import get_object_detection_service
from .services.vlm_service import get_vlm_service

# Load settings first (needed for logging config)
settings = get_settings()

# WebSocket CORS Middleware - adds Access-Control-Allow-Origin to WebSocket handshake
class WebSocketCORSMiddleware:
    def __init__(self, app: ASGIApp, allow_origins: list[str] | None = None, allow_origin_regex: str | None = None):
        self.app = app
        self.allow_origins = allow_origins or []
        self.allow_origin_regex = re.compile(allow_origin_regex) if allow_origin_regex else None

    def is_origin_allowed(self, origin: str) -> bool:
        if origin in self.allow_origins:
            return True
        if self.allow_origin_regex and self.allow_origin_regex.match(origin):
            return True
        return False

    async def __call__(self, scope: Scope, receive: Receive, send: Send):
        if scope["type"] == "websocket":
            # Extract Origin header
            headers = dict(scope.get("headers", []))
            origin = headers.get(b"origin", b"").decode("latin-1")

            if origin and self.is_origin_allowed(origin):
                # Wrap send to inject CORS headers into websocket.accept
                async def send_wrapper(message):
                    if message["type"] == "websocket.accept":
                        message.setdefault("headers", [])
                        message["headers"].extend([
                            (b"access-control-allow-origin", origin.encode("latin-1")),
                            (b"access-control-allow-credentials", b"true"),
                        ])
                    await send(message)

                await self.app(scope, receive, send_wrapper)
                return

        await self.app(scope, receive, send)


# Configure structured logging
setup_structured_logging(
    level=settings.log_level,
    json_format=settings.log_format == "json"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for startup and shutdown"""
    # Startup
    logger.info("Starting Assistive AI Platform...")

    # Warm up object detection model
    try:
        logger.info("Warming up object detection model...")
        detection_service = get_object_detection_service()
        # Create a dummy image for warm-up
        import numpy as np
        dummy_img = np.zeros((480, 640, 3), dtype=np.uint8)
        detection_service.detect_objects(dummy_img)
        logger.info("Object detection model warmed up successfully")
    except Exception as e:
        logger.warning(f"Object detection warm-up failed: {e}")

    # Warm up VLM model
    try:
        logger.info("Warming up VLM model...")
        vlm_service = get_vlm_service()
        vlm_service.warm_up()
        logger.info("VLM model warmed up successfully")
    except Exception as e:
        logger.warning(f"VLM warm-up failed: {e}")

    # Initialize OCR service (loads model on first use)
    try:
        from .services.ocr_service import get_ocr_service
        get_ocr_service()
        logger.info("OCR service initialized")
    except Exception as e:
        logger.warning(f"OCR service initialization failed: {e}")

    logger.info("Assistive AI Platform started successfully")

    # Initialize Prometheus app info
    init_app_info(version="1.0.0", environment=settings.environment)

    yield

    # Shutdown
    logger.info("Shutting down Assistive AI Platform...")
    try:
        from .services.tts_service import get_tts_service
        tts_service = get_tts_service()
        tts_service.stop()
        logger.info("TTS service stopped")
    except Exception as e:
        logger.error(f"Error stopping TTS service: {e}")

    # Stop token manager cleanup thread
    try:
        if token_manager:
            token_manager.stop_cleanup()
            logger.info("Token manager cleanup thread stopped")
    except Exception as e:
        logger.error(f"Error stopping token manager: {e}")

    # Shutdown ThreadPoolExecutor for inference tasks
    try:
        INFERENCE_EXECUTOR.shutdown(wait=True, cancel_futures=True)
        logger.info("Inference thread pool shut down")
    except Exception as e:
        logger.error(f"Error shutting down inference thread pool: {e}")

    logger.info("Assistive AI Platform shut down complete")


app = FastAPI(
    title="Assistive AI Platform",
    description="Real-time computer vision and multimodal AI for visually impaired users",
    version="1.0.0",
    lifespan=lifespan
)

# Rate limiting middleware (if enabled) - MUST BE FIRST to reject early
if settings.rate_limit_enabled:
    app.add_middleware(RateLimitMiddleware)
    logger.info("Rate limiting enabled")

# Request ID middleware - added early to track all requests
app.add_middleware(RequestIDMiddleware)
logger.info("Request ID middleware enabled")

# WebSocket CORS Middleware - must be added BEFORE CORSMiddleware to handle WebSocket upgrade
app.add_middleware(
    WebSocketCORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3002",
        "http://127.0.0.1:3002",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ],
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1|(\d{1,3}\.){3}\d{1,3})(:\d+)?$",
)

# CORS middleware for frontend communication
from fastapi.middleware.cors import CORSMiddleware

# For WebSocket support, we need to allow the upgrade request (GET with Upgrade headers)
cors_allowed_methods = settings.allowed_methods + ["OPTIONS", "HEAD"]

# Explicit dev origins - no wildcard for security
if settings.environment == "development":
    dev_origins = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3002",
        "http://127.0.0.1:3002",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ]
    # Allow tunnel origins for mobile testing (ngrok, cloudflare tunnel, etc.)
    tunnel_host = os.getenv("TUNNEL_HOST")
    if tunnel_host:
        dev_origins.append(f"https://{tunnel_host}")
        dev_origins.append(f"http://{tunnel_host}")

    # Also allow LAN IPs for mobile/network testing (e.g., http://192.168.x.x:3000)
    # In development, we allow all origins with credentials for easier testing
    # This is safe because dev environment is not exposed to internet
    app.add_middleware(
        CORSMiddleware,
        allow_origins=dev_origins,
        allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1|(\d{1,3}\.){3}\d{1,3})(:\d+)?$",
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
else:
    # Production: strict origins from settings
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=cors_allowed_methods,
        allow_headers=settings.allowed_headers + ["Upgrade", "Connection", "Sec-WebSocket-Key", "Sec-WebSocket-Version"],
    )


# Global exception handler for validation errors
@app.exception_handler(413)
async def request_entity_too_large_handler(request: Request, exc):
    max_kb = settings.max_frame_size_bytes // 1024
    return JSONResponse(
        status_code=413,
        content={"detail": f"Frame size exceeds maximum allowed ({max_kb}KB). Please reduce image quality or resolution."}
    )


# Frame-accepting endpoints that need size validation
FRAME_ENDPOINTS = {"/api/detect", "/api/ocr", "/api/describe", "/api/speak"}


@app.middleware("http")
async def validate_frame_size(request: Request, call_next):
    """Middleware to validate frame size in requests"""
    # Check content length for frame endpoints
    if request.url.path in FRAME_ENDPOINTS:
        content_length = request.headers.get("content-length")
        max_allowed = get_max_frame_size_base64()
        if content_length and int(content_length) > max_allowed:
            max_kb = settings.max_frame_size_bytes // 1024
            return JSONResponse(
                status_code=413,
                content={"detail": f"Request too large. Maximum frame size is {max_kb}KB."}
            )
    return await call_next(request)


@app.get("/health")
async def health_check():
    """Comprehensive health check for all services"""
    import os

    from .services.object_detection_service import get_object_detection_service
    from .services.ocr_service import get_ocr_service
    from .services.redis_service import get_redis_service
    from .services.tts_service import get_tts_service
    from .services.vlm_service import get_vlm_service

    health_status = {
        "status": "ok",
        "service": "Assistive AI Platform",
        "version": "1.0.0",
        "checks": {}
    }

    overall_healthy = True

    # Check Object Detection Service
    try:
        detection_service = get_object_detection_service()
        detector = detection_service.detector
        model_loaded = detector.session is not None
        model_path = detector.model_path
        model_exists = os.path.exists(model_path) if model_path else False

        health_status["checks"]["object_detection"] = {
            "status": "healthy" if model_loaded and model_exists else "unhealthy",
            "model_loaded": model_loaded,
            "model_path": model_path,
            "model_file_exists": model_exists,
            "performance_ok": detection_service.is_performance_acceptable()
        }
        if not (model_loaded and model_exists):
            overall_healthy = False
    except Exception as e:
        health_status["checks"]["object_detection"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        overall_healthy = False

    # Check OCR Service
    try:
        ocr_service = get_ocr_service()
        reader_loaded = ocr_service.reader is not None

        health_status["checks"]["ocr"] = {
            "status": "healthy" if reader_loaded else "unhealthy",
            "reader_loaded": reader_loaded,
            "languages": ocr_service.languages,
            "gpu_enabled": ocr_service.gpu
        }
        if not reader_loaded:
            overall_healthy = False
    except Exception as e:
        health_status["checks"]["ocr"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        overall_healthy = False

    # Check VLM Service
    try:
        vlm_service = get_vlm_service()
        model_loaded = vlm_service._model_loaded
        device = vlm_service._device
        model_name = vlm_service.config.get("model_name", "unknown")

        health_status["checks"]["vlm"] = {
            "status": "healthy" if model_loaded else "unhealthy",
            "model_loaded": model_loaded,
            "model_name": model_name,
            "device": device
        }
        if not model_loaded:
            overall_healthy = False
    except Exception as e:
        health_status["checks"]["vlm"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        overall_healthy = False

    # Check TTS Service
    try:
        tts_service = get_tts_service()
        engine_available = tts_service.engine is not None

        health_status["checks"]["tts"] = {
            "status": "healthy" if engine_available else "unhealthy",
            "engine_available": engine_available,
            "is_speaking": tts_service.is_speaking,
            "queue_size": tts_service.get_queue_size()
        }
        if not engine_available:
            overall_healthy = False
    except Exception as e:
        health_status["checks"]["tts"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        overall_healthy = False

    # Check Redis Connection
    try:
        redis_service = get_redis_service()
        redis_healthy = redis_service.is_connected
        if redis_healthy:
            redis_healthy = redis_service.ping()

        health_status["checks"]["redis"] = {
            "status": "healthy" if redis_healthy else "unhealthy",
            "connected": redis_service.is_connected,
            "ping_ok": redis_healthy if redis_service.is_connected else False
        }
        if not redis_healthy:
            # Redis is optional, don't mark overall as unhealthy
            health_status["checks"]["redis"]["note"] = "Redis is optional for core functionality"
    except Exception as e:
        health_status["checks"]["redis"] = {
            "status": "unhealthy",
            "error": str(e),
            "note": "Redis is optional for core functionality"
        }

    # Set overall status
    health_status["status"] = "healthy" if overall_healthy else "degraded"

    return health_status


@app.get("/")
async def root():
    return {
        "service": "Assistive AI Platform",
        "version": "1.0.0",
        "description": "Real-time computer vision and multimodal AI for visually impaired users",
        "endpoints": {
            "health": "/health",
            "metrics": "/metrics",
            "detect": "/detect",
            "ocr": "/ocr",
            "describe": "/describe",
            "tts": "/speak",
            "websocket": "/ws/{client_id}"
        }
    }


@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint."""
    return await metrics_endpoint()


# Include routers
app.include_router(inference.router, prefix="/api", tags=["inference"])
app.include_router(ocr.router, prefix="/api", tags=["ocr"])
app.include_router(vlm.router, prefix="/api", tags=["vlm"])
app.include_router(tts.router, prefix="/api", tags=["tts"])
from .api.websocket import websocket_endpoint
app.router.websocket("/ws/{client_id}")(websocket_endpoint)

# Test WebSocket route added directly
from fastapi import WebSocket, WebSocketDisconnect


@app.websocket("/api/ws-test/{client_id}")
async def websocket_test_endpoint(websocket: WebSocket, client_id: str):
    await websocket.accept()
    await websocket.send_text(json.dumps({"status": "connected", "client_id": client_id}))
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_text(json.dumps({"echo": data}))
    except WebSocketDisconnect:
        pass


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)