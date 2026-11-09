"""
VLM (Vision-Language Model) API Endpoint
Handles scene description requests using the VLMService
"""

import base64
import logging

import cv2
import numpy as np
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ..core.auth import get_current_user_id
from ..core.config import get_settings
from ..core.validation import validate_frame_size_base64, validate_frame_size_decoded
from ..services.vlm_service import get_vlm_service

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize VLM service (singleton)
vlm_service = get_vlm_service()


class FrameRequest(BaseModel):
    frame: str  # base64 encoded JPEG image


class SceneDescription(BaseModel):
    description: str
    quality_score: float  # 0-1 quality assessment (not model confidence)
    source: str  # "blip", "template", "static"
    fallback: bool  # True if fallback method used
    generation_time_ms: float
    quality_issues: list[str] = []


class VLMResponse(BaseModel):
    description: SceneDescription


@router.post("/describe", response_model=VLMResponse)
async def describe_scene(request: FrameRequest, user_id: str = Depends(get_current_user_id)):
    """
    Generate scene description using Vision-Language Model (BLIP) via VLMService
    Returns quality-assessed description with fallback chain: BLIP -> Template -> Static
    """
    try:
        # Validate frame size (base64)
        validate_frame_size_base64(request.frame)

        # Decode base64 image
        try:
            img_data = base64.b64decode(request.frame)

            # Additional validation: check decoded size
            validate_frame_size_decoded(img_data)

            nparr = np.frombuffer(img_data, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if img is None:
                raise HTTPException(status_code=400, detail="Invalid image")
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Could not process image: {e}")

        # Generate description using VLM service (includes quality checks and fallbacks)
        result = vlm_service.describe_scene(img)

        logger.info(
            f"VLM scene description generated in {result.get('generation_time_ms', 0):.2f}ms: "
            f"'{result.get('description', '')[:50]}...' "
            f"(source: {result.get('source', 'unknown')}, quality: {result.get('quality_score', 0):.2f}, "
            f"fallback: {result.get('fallback', False)}, issues: {result.get('quality_issues', [])})"
        )

        return VLMResponse(description=SceneDescription(
            description=result.get("description", "Scene description unavailable"),
            quality_score=result.get("quality_score", 0.0),
            source=result.get("source", "unknown"),
            fallback=result.get("fallback", False),
            generation_time_ms=result.get("generation_time_ms", 0.0),
            quality_issues=result.get("quality_issues", [])
        ))

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in VLM scene description: {e}")
        return VLMResponse(description=SceneDescription(
            description="Scene description temporarily unavailable",
            quality_score=0.0,
            source="error",
            fallback=True,
            generation_time_ms=0.0,
            quality_issues=["service_error"]
        ))


@router.get("/status")
async def get_vlm_status():
    """Get VLM service status and performance stats"""
    try:
        stats = vlm_service.get_performance_stats()
        return {
            "model_loaded": vlm_service._model_loaded,
            "device": vlm_service._device,
            "performance": stats
        }
    except Exception as e:
        logger.error(f"Error getting VLM status: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get VLM status: {e!s}")


@router.post("/warmup")
async def warmup_vlm():
    """Warm up the VLM model to reduce latency on first real request"""
    try:
        vlm_service.warm_up()
        return {"success": True, "message": "VLM model warmed up"}
    except Exception as e:
        logger.error(f"Error warming up VLM: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to warm up VLM: {e!s}")