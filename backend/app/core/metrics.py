"""
Prometheus Metrics for Assistive AI Platform
Provides /metrics endpoint for monitoring and alerting
"""
import time
from functools import wraps
from typing import Callable, Any

from prometheus_client import (
    Counter,
    Histogram,
    Gauge,
    Info,
    generate_latest,
    CONTENT_TYPE_LATEST,
    CollectorRegistry,
)
from fastapi import Response
from fastapi.responses import PlainTextResponse

# Custom registry to avoid conflicts
registry = CollectorRegistry()

# Application info
app_info = Info(
    "assistive_ai_platform",
    "Assistive AI Platform information",
    registry=registry
)

# Request metrics
http_requests_total = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
    registry=registry
)

http_request_duration_seconds = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint"],
    buckets=[0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0],
    registry=registry
)

# WebSocket metrics
ws_connections_active = Gauge(
    "ws_connections_active",
    "Currently active WebSocket connections",
    registry=registry
)

ws_connections_total = Counter(
    "ws_connections_total",
    "Total WebSocket connections",
    ["status"],  # connected, disconnected, error
    registry=registry
)

ws_messages_total = Counter(
    "ws_messages_total",
    "Total WebSocket messages",
    ["direction", "type"],  # direction: sent/received, type: frame/result/ping/pong/error
    registry=registry
)

ws_message_size_bytes = Histogram(
    "ws_message_size_bytes",
    "WebSocket message size in bytes",
    ["direction"],
    buckets=[100, 1000, 10000, 100000, 500000, 1000000, 5000000],
    registry=registry
)

# Inference metrics
inference_duration_seconds = Histogram(
    "inference_duration_seconds",
    "Inference duration in seconds",
    ["service", "operation"],  # service: detection/ocr/vlm/tts, operation: detect/describe/recognize/speak
    buckets=[0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0],
    registry=registry
)

inference_total = Counter(
    "inference_total",
    "Total inference requests",
    ["service", "status"],  # status: success/error/fallback
    registry=registry
)

inference_fallback_total = Counter(
    "inference_fallback_total",
    "Total fallback activations",
    ["service", "fallback_type"],  # fallback_type: template/static/quality
    registry=registry
)

# Detection metrics
detections_per_frame = Histogram(
    "detections_per_frame",
    "Number of detections per frame",
    buckets=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 15, 20],
    registry=registry
)

detection_confidence = Histogram(
    "detection_confidence",
    "Detection confidence scores",
    buckets=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.99, 1.0],
    registry=registry
)

detection_distance_meters = Histogram(
    "detection_distance_meters",
    "Estimated detection distance in meters",
    buckets=[0.5, 1.0, 1.5, 2.0, 3.0, 5.0, 10.0, 20.0, 50.0],
    registry=registry
)

emergency_alerts_total = Counter(
    "emergency_alerts_total",
    "Total emergency alerts triggered",
    ["alert_type", "label"],  # alert_type: proximity/approaching
    registry=registry
)

# VLM metrics
vlm_quality_score = Histogram(
    "vlm_quality_score",
    "VLM generation quality score (0-1)",
    buckets=[0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    registry=registry
)

vlm_token_entropy = Histogram(
    "vlm_token_entropy",
    "VLM token entropy (confidence proxy)",
    buckets=[0.0, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0],
    registry=registry
)

vlm_generation_time_seconds = Histogram(
    "vlm_generation_time_seconds",
    "VLM generation time in seconds",
    buckets=[0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0, 30.0],
    registry=registry
)

# OCR metrics
ocr_confidence = Histogram(
    "ocr_confidence",
    "OCR confidence scores",
    buckets=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.99, 1.0],
    registry=registry
)

ocr_corrections_total = Counter(
    "ocr_corrections_total",
    "Total OCR text corrections applied",
    ["type"],  # rule-based, lm-based
    registry=registry
)

# System metrics
model_load_duration_seconds = Histogram(
    "model_load_duration_seconds",
    "Model loading duration in seconds",
    ["model"],  # yolo, vlm, ocr
    buckets=[1.0, 2.5, 5.0, 10.0, 30.0, 60.0, 120.0, 300.0],
    registry=registry
)

redis_operations_total = Counter(
    "redis_operations_total",
    "Total Redis operations",
    ["operation", "status"],  # operation: get/set/delete/ping, status: success/error
    registry=registry
)

token_blacklist_size = Gauge(
    "token_blacklist_size",
    "Current size of token blacklist",
    registry=registry
)

# Offline mode metric
offline_mode_active = Gauge(
    "offline_mode_active",
    "Whether offline mode is active (1) or not (0)",
    registry=registry
)

# Performance SLA metrics
sla_latency_violation_total = Counter(
    "sla_latency_violation_total",
    "Total SLA latency violations (>50ms for detection)",
    ["service"],
    registry=registry
)

sla_fps_violation_total = Counter(
    "sla_fps_violation_total",
    "Total SLA FPS violations (<15 FPS)",
    registry=registry
)


def record_http_request(method: str, endpoint: str, status: int, duration: float):
    """Record HTTP request metrics."""
    http_requests_total.labels(method=method, endpoint=endpoint, status=str(status)).inc()
    http_request_duration_seconds.labels(method=method, endpoint=endpoint).observe(duration)


def record_ws_connection(status: str):
    """Record WebSocket connection event."""
    ws_connections_total.labels(status=status).inc()
    if status == "connected":
        ws_connections_active.inc()
    elif status in ("disconnected", "error"):
        ws_connections_active.dec()


def record_ws_message(direction: str, msg_type: str, size: int):
    """Record WebSocket message metrics."""
    ws_messages_total.labels(direction=direction, type=msg_type).inc()
    ws_message_size_bytes.labels(direction=direction).observe(size)


def record_inference(service: str, operation: str, duration: float, status: str):
    """Record inference metrics."""
    inference_duration_seconds.labels(service=service, operation=operation).observe(duration)
    inference_total.labels(service=service, status=status).inc()


def record_fallback(service: str, fallback_type: str):
    """Record fallback activation."""
    inference_fallback_total.labels(service=service, fallback_type=fallback_type).inc()


def record_detection(count: int, confidences: list[float], distances: list[float]):
    """Record detection metrics."""
    detections_per_frame.observe(count)
    for conf in confidences:
        detection_confidence.observe(conf)
    for dist in distances:
        detection_distance_meters.observe(dist)


def record_emergency_alert(alert_type: str, label: str):
    """Record emergency alert."""
    emergency_alerts_total.labels(alert_type=alert_type, label=label).inc()


def record_vlm_quality(score: float, entropy: float, gen_time: float):
    """Record VLM quality metrics."""
    vlm_quality_score.observe(score)
    vlm_token_entropy.observe(entropy)
    vlm_generation_time_seconds.observe(gen_time)


def record_ocr_confidence(confidence: float):
    """Record OCR confidence."""
    ocr_confidence.observe(confidence)


def record_ocr_correction(correction_type: str):
    """Record OCR correction."""
    ocr_corrections_total.labels(type=correction_type).inc()


def record_model_load(model: str, duration: float):
    """Record model load time."""
    model_load_duration_seconds.labels(model=model).observe(duration)


def record_redis_operation(operation: str, status: str):
    """Record Redis operation."""
    redis_operations_total.labels(operation=operation, status=status).inc()


def set_offline_mode(active: bool):
    """Set offline mode gauge."""
    offline_mode_active.set(1 if active else 0)


def record_sla_violation(service: str, violation_type: str):
    """Record SLA violation."""
    if violation_type == "latency":
        sla_latency_violation_total.labels(service=service).inc()
    elif violation_type == "fps":
        sla_fps_violation_total.inc()


def metrics_endpoint() -> Response:
    """Prometheus metrics endpoint."""
    return PlainTextResponse(
        content=generate_latest(registry).decode("utf-8"),
        media_type=CONTENT_TYPE_LATEST
    )


# Decorator for timing functions
def timed_inference(service: str, operation: str):
    """Decorator to time inference functions and record metrics."""
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(func)
        def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
            start = time.time()
            try:
                result = func(*args, **kwargs)
                record_inference(service, operation, time.time() - start, "success")
                return result
            except Exception as e:
                record_inference(service, operation, time.time() - start, "error")
                raise

        @wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            start = time.time()
            try:
                result = await func(*args, **kwargs)
                record_inference(service, operation, time.time() - start, "success")
                return result
            except Exception as e:
                record_inference(service, operation, time.time() - start, "error")
                raise

        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper

    return decorator


# Initialize app info
def init_app_info(version: str = "1.0.0", environment: str = "development"):
    """Initialize application info metric."""
    app_info.info({"version": version, "environment": environment})