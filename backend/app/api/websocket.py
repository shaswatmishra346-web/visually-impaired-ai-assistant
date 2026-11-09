"""
WebSocket Endpoint for Real-time Assistive AI Processing
Handles real-time video frame processing with object detection, OCR, and scene description
Includes emergency override and offline mode support for safety-critical features
"""

import asyncio
import base64
import hashlib
import json
import logging
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    WebSocket,
    WebSocketDisconnect,
    status,
)
from pydantic import BaseModel, Field, field_validator

from ..core.auth import token_manager, verify_token
from ..core.config import get_settings
from ..core.geometry import estimate_distance, format_detection, get_direction
from ..core.validation import get_max_frame_size_base64, validate_base64_encoding
from ..services.object_detection_service import get_object_detection_service
from ..services.ocr_service import get_ocr_service
from ..services.redis_service import get_redis_service
from ..services.vlm_service import get_vlm_service

router = APIRouter()

logger = logging.getLogger(__name__)

# Load settings for frame size validation
settings = get_settings()
MAX_FRAME_SIZE_BASE64 = get_max_frame_size_base64()

# WebSocket heartbeat settings
WS_HEARTBEAT_INTERVAL = settings.ws_heartbeat_interval  # seconds
WS_HEARTBEAT_TIMEOUT = WS_HEARTBEAT_INTERVAL * 3  # 3x interval for timeout

# Thread pool for CPU/GPU-bound inference tasks (prevents blocking event loop)
# Max workers = number of CPU cores or 4, whichever is smaller
import os
INFERENCE_EXECUTOR = ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 4))

# Emergency override settings
EMERGENCY_DISTANCE_THRESHOLD = 1.0  # meters - objects closer trigger emergency
EMERGENCY_CLASSES = {"person", "car", "truck", "bus", "motorcycle", "bicycle", "stop sign", "traffic light", "fire hydrant"}
EMERGENCY_DEBOUNCE_SECONDS = 3.0  # Don't repeat same alert within this time
EMERGENCY_APPROACH_RATE = 0.5  # m/frame - rapidly approaching threshold

# Offline mode settings
MAX_CONSECUTIVE_FAILURES = 3  # Number of consecutive failures before offline mode


class FrameMessage(BaseModel):
    """WebSocket frame message with validation."""
    frame: str = Field(..., description="Base64 encoded JPEG image")
    timestamp: Optional[float] = Field(None, description="Optional client timestamp")
    client_id: Optional[str] = Field(None, description="Optional client identifier")

    @field_validator("frame")
    @classmethod
    def validate_frame(cls, v: str) -> str:
        if not v:
            raise ValueError("Frame data cannot be empty")
        # Basic base64 validation
        validate_base64_encoding(v)
        # Check size
        if len(v) > MAX_FRAME_SIZE_BASE64:
            max_kb = settings.max_frame_size_bytes // 1024
            raise ValueError(f"Frame size exceeds maximum allowed ({max_kb}KB decoded)")
        return v


class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket, max_msg_size: int | None = None):
        await websocket.accept(max_msg_size=max_msg_size)
        self.active_connections.append(websocket)
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception as e:
                logger.debug("Failed to send message to client: %s", e)


manager = ConnectionManager()


@dataclass
class EmergencyState:
    """Track emergency alert state for debouncing."""
    last_alert_time: float = 0
    last_alert_key: str = ""  # e.g., "person_left_0.8"
    last_distances: dict = None  # label -> distance for approach detection

    def __post_init__(self):
        if self.last_distances is None:
            self.last_distances = {}


def compute_frame_hash(frame_b64: str) -> str:
    """Compute SHA256 hash of decoded frame bytes for deduplication.

    Hashes the raw image bytes, not the base64 string, to ensure
    identical images produce identical hashes regardless of encoding variations.
    """
    img_data = base64.b64decode(frame_b64)
    return hashlib.sha256(img_data).hexdigest()


def validate_frame_size(frame_b64: str) -> bool:
    """Validate frame size to prevent DoS attacks. Returns True if valid, False otherwise."""
    return len(frame_b64) <= MAX_FRAME_SIZE_BASE64


def check_emergency_conditions(detections: list, emergency_state: EmergencyState, image_width: int, image_height: int) -> list[dict]:
    """
    Check detections for emergency conditions.

    Returns list of emergency alerts to trigger.
    """
    alerts = []
    now = time.time()

    for det in detections:
        label = det.get("label", "").lower()
        distance = det.get("distance", float('inf'))
        direction = det.get("direction", "center")

        # Check 1: Close proximity to emergency classes
        if label in EMERGENCY_CLASSES and distance < EMERGENCY_DISTANCE_THRESHOLD:
            alert_key = f"{label}_{direction}_{distance:.1f}"
            if now - emergency_state.last_alert_time > EMERGENCY_DEBOUNCE_SECONDS or alert_key != emergency_state.last_alert_key:
                alerts.append({
                    "type": "proximity",
                    "label": label,
                    "distance": distance,
                    "direction": direction,
                    "message": f"Warning: {label} at {distance:.1f} meters, {direction}"
                })
                emergency_state.last_alert_time = now
                emergency_state.last_alert_key = alert_key

        # Check 2: Rapidly approaching object
        if label in emergency_state.last_distances:
            prev_distance = emergency_state.last_distances[label]
            approach_rate = prev_distance - distance  # positive = getting closer
            if approach_rate > EMERGENCY_APPROACH_RATE and distance < 3.0:
                alert_key = f"approaching_{label}_{direction}"
                if now - emergency_state.last_alert_time > EMERGENCY_DEBOUNCE_SECONDS or alert_key != emergency_state.last_alert_key:
                    alerts.append({
                        "type": "approaching",
                        "label": label,
                        "distance": distance,
                        "direction": direction,
                        "approach_rate": approach_rate,
                        "message": f"Alert: {label} approaching rapidly at {approach_rate:.1f}m/frame, {direction}"
                    })
                    emergency_state.last_alert_time = now
                    emergency_state.last_alert_key = alert_key

        # Update last distance for approach detection
        emergency_state.last_distances[label] = distance

    # Clean up old distance entries
    current_labels = {d.get("label", "").lower() for d in detections}
    emergency_state.last_distances = {k: v for k, v in emergency_state.last_distances.items() if k in current_labels}

    return alerts


def run_local_emergency_check(image: np.ndarray, detections: list, emergency_state: EmergencyState) -> list[dict]:
    """
    Run emergency detection locally (for offline mode).
    Uses the same logic but can be called without backend.
    """
    return check_emergency_conditions(detections, emergency_state, image.shape[1], image.shape[0])


# Simple test WebSocket endpoint without auth
@router.websocket("/ws-test/{client_id}")
async def websocket_test_endpoint(
    websocket: WebSocket,
    client_id: str
):
    await websocket.accept()
    await websocket.send_text(json.dumps({"status": "connected", "client_id": client_id}))
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_text(json.dumps({"echo": data}))
    except WebSocketDisconnect:
        pass


# Optional token dependency for WebSocket (allows development without auth)
async def get_optional_ws_user_id(
    websocket: WebSocket,
    token: str | None = Query(None)
) -> str:
    """Extract user ID from WebSocket query parameter token, or generate a temp one for dev."""
    if token:
        payload = verify_token(token)
        if payload and payload.get("type") == "access":
            user_id = payload.get("sub")
            if user_id and not token_manager.is_blacklisted(token):
                return user_id

    # Development fallback: generate a temporary token/user
    settings = get_settings()
    if settings.environment == "development":
        return f"dev_user_{websocket.client.host}"

    await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="Authentication required")
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")


@router.websocket("/ws/{client_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    client_id: str,
    user_id: str = Depends(get_optional_ws_user_id)
):
    # Set max message size to prevent OOM from oversized frames
    max_msg_size = settings.ws_max_message_size
    await manager.connect(websocket, max_msg_size=max_msg_size)
    logger.info(f"WebSocket connected for user: {user_id}")

    # Initialize services
    detection_service = get_object_detection_service()
    ocr_service = get_ocr_service()
    vlm_service = get_vlm_service()

    # Frame deduplication
    last_frame_hash: str | None = None

    # Heartbeat tracking
    last_pong_time = time.time()
    heartbeat_task: asyncio.Task | None = None

    # Emergency state tracking
    emergency_state = EmergencyState()

    # Offline mode tracking
    offline_mode = False
    consecutive_failures = 0

    async def heartbeat_sender():
        """Send periodic ping messages to keep connection alive."""
        nonlocal last_pong_time
        try:
            while True:
                await asyncio.sleep(WS_HEARTBEAT_INTERVAL)
                try:
                    await websocket.send_text(json.dumps({"type": "ping", "timestamp": time.time()}))
                except Exception as e:
                    logger.debug(f"Heartbeat send failed: {e}")
                    break
        except asyncio.CancelledError:
            pass

    async def handle_pong(message: dict):
        """Handle pong response from client."""
        nonlocal last_pong_time
        if message.get("type") == "pong":
            last_pong_time = time.time()

    # Start heartbeat task
    heartbeat_task = asyncio.create_task(heartbeat_sender())

    try:
        while True:
            # Check for stale connection (no pong received within timeout)
            if time.time() - last_pong_time > WS_HEARTBEAT_TIMEOUT:
                logger.warning(f"WebSocket connection stale (no pong for {WS_HEARTBEAT_TIMEOUT}s), closing")
                await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="Heartbeat timeout")
                break

            # Expect to receive JSON with a base64-encoded frame or pong
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=1.0)
            except asyncio.TimeoutError:
                # No message received, continue loop to check heartbeat
                continue
            except WebSocketDisconnect:
                break

            try:
                message = json.loads(data)
            except json.JSONDecodeError:
                await websocket.send_text(json.dumps({"error": "Invalid JSON"}))
                continue

            # Handle pong messages
            if isinstance(message, dict) and message.get("type") == "pong":
                await handle_pong(message)
                continue

            # Handle frame messages
            try:
                frame_message = FrameMessage(**message)
                frame_b64 = frame_message.frame
            except ValueError as e:
                await websocket.send_text(json.dumps({"error": str(e)}))
                continue

            # Frame deduplication - skip if identical to last frame
            frame_hash = compute_frame_hash(frame_b64)
            if frame_hash == last_frame_hash:
                # Send cached/previous results instead of reprocessing
                continue
            last_frame_hash = frame_hash

            # Decode base64 image
            try:
                img_data = base64.b64decode(frame_b64)

                # Additional validation: check decoded size
                max_frame_size = settings.max_frame_size_bytes
                if len(img_data) > max_frame_size:
                    await websocket.send_text(json.dumps({
                        "error": f"Decoded frame size exceeds maximum allowed ({max_frame_size} bytes)"
                    }))
                    continue

                nparr = np.frombuffer(img_data, np.uint8)
                img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                if img is None:
                    await websocket.send_text(json.dumps({"error": "Invalid image"}))
                    continue
            except Exception as e:
                await websocket.send_text(json.dumps({"error": f"Could not process image: {e}"}))
                continue

            # Initialize response containers
            detections = []
            ocr_results = []
            scene_description = ""
            vlm_source = "unknown"
            vlm_fallback = False

            # Process frame with inference services
            processing_failed = False

            # Call object detection service directly
            try:
                detection_result = detection_service.detect_objects(img)
                raw_detections = detection_result.get('detections', [])

                # Format detections with distance and direction estimation
                image_height, image_width = img.shape[:2]

                for det in raw_detections:
                    formatted = format_detection(det, image_width, image_height)
                    detections.append(formatted)

            except Exception as e:
                logger.error(f"Detection failed: {e}")
                processing_failed = True

            # Call OCR service directly
            try:
                ocr_results = ocr_service.recognize_text(img)
            except Exception as e:
                logger.error(f"OCR failed: {e}")
                processing_failed = True

            # Call VLM service directly (with detections for template fallback)
            try:
                vlm_result = vlm_service.describe_scene(img, detections)
                scene_description = vlm_result.get("description", "")
                vlm_source = vlm_result.get("source", "unknown")
                vlm_fallback = vlm_result.get("fallback", False)
            except Exception as e:
                logger.error(f"VLM failed: {e}")
                scene_description = "Scene description temporarily unavailable"
                processing_failed = True

            # Check emergency conditions (works offline too)
            emergency_alerts = check_emergency_conditions(detections, emergency_state, img.shape[1], img.shape[0])

            # Track consecutive failures for offline mode detection
            if processing_failed:
                consecutive_failures += 1
            else:
                consecutive_failures = 0

            # Detect offline mode (backend services failing)
            was_offline = offline_mode
            if consecutive_failures >= MAX_CONSECUTIVE_FAILURES:
                offline_mode = True
            elif consecutive_failures == 0:
                offline_mode = False

            # Notify client of mode change
            if offline_mode != was_offline:
                await websocket.send_text(json.dumps({
                    "type": "mode_change",
                    "offline_mode": offline_mode,
                    "message": "Switched to offline mode - core safety features active" if offline_mode else "Back online - all features restored"
                }))

            # Send back the combined results
            result = {
                "detections": detections,
                "ocr_results": ocr_results,
                "scene_description": scene_description,
                "vlm_source": vlm_source,
                "vlm_fallback": vlm_fallback,
                "offline_mode": offline_mode,
                "emergency_alerts": emergency_alerts
            }
            await websocket.send_text(json.dumps(result))

    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        # Cleanup
        if heartbeat_task and not heartbeat_task.done():
            heartbeat_task.cancel()
            try:
                await asyncio.wait_for(heartbeat_task, timeout=1.0)
            except (asyncio.CancelledError, asyncio.TimeoutError):
                pass
        manager.disconnect(websocket)


# Export for offline/frontend use
__all__ = ["check_emergency_conditions", "run_local_emergency_check", "EmergencyState", "EMERGENCY_DISTANCE_THRESHOLD", "EMERGENCY_CLASSES", "MAX_CONSECUTIVE_FAILURES"]