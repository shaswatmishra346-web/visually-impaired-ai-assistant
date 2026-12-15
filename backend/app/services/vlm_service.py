"""
VLM (Vision-Language Model) Service
Handles scene description using Vision-Language Models (Mini-LLaVA, LLaVA, BLIP)
Supports multiple model backends with quality assessment and fallback chain.
"""

import concurrent.futures
import logging
import os
import re
import threading
import time
from enum import Enum
from typing import Any

import cv2
import numpy as np
import torch
from PIL import Image
from transformers import AutoModelForCausalLM, AutoProcessor, BlipForConditionalGeneration

from ..core.config import get_settings

logger = logging.getLogger(__name__)


class VLMModelType(Enum):
    """Supported VLM model types"""
    BLIP = "blip"                    # Fast captioning, lower quality
    MINI_LLAVA = "mini_llava"        # Mini-LLaVA - lightweight VLM
    LLAVA = "llava"                  # Full LLaVA - high quality
    LLAVA_NEXT = "llava_next"        # LLaVA-NeXT - latest, best quality


# Model configurations
VLM_MODEL_CONFIGS = {
    VLMModelType.BLIP: {
        "model_name": "Salesforce/blip-image-captioning-base",
        "processor_class": "AutoProcessor",
        "model_class": "BlipForConditionalGeneration",
        "max_new_tokens": 100,
        "supports_conversation": False,
        "description": "Fast image captioning, limited reasoning"
    },
    VLMModelType.MINI_LLAVA: {
        "model_name": "liuhaotian/llava-v1.5-7b",  # or smaller variant
        "processor_class": "AutoProcessor",
        "model_class": "AutoModelForCausalLM",
        "max_new_tokens": 200,
        "supports_conversation": True,
        "description": "Lightweight LLaVA variant, good quality/speed balance"
    },
    VLMModelType.LLAVA: {
        "model_name": "liuhaotian/llava-v1.5-7b",
        "processor_class": "AutoProcessor",
        "model_class": "AutoModelForCausalLM",
        "max_new_tokens": 300,
        "supports_conversation": True,
        "description": "Full LLaVA, high quality vision-language reasoning"
    },
    VLMModelType.LLAVA_NEXT: {
        "model_name": "llava-hf/llava-v1.6-mistral-7b-hf",
        "processor_class": "AutoProcessor",
        "model_class": "AutoModelForCausalLM",
        "max_new_tokens": 300,
        "supports_conversation": True,
        "description": "LLaVA-NeXT with Mistral, best quality"
    }
}

def _map_model_name_to_type(model_name: str) -> VLMModelType:
    """Map a model name string to the appropriate VLMModelType"""
    model_name_lower = model_name.lower()
    if "blip" in model_name_lower:
        return VLMModelType.BLIP
    elif "mini" in model_name_lower or "llava-v1.5" in model_name_lower:
        return VLMModelType.MINI_LLAVA
    elif "llava-next" in model_name_lower or "llava-v1.6" in model_name_lower or "mistral" in model_name_lower:
        return VLMModelType.LLAVA_NEXT
    elif "llava" in model_name_lower:
        return VLMModelType.LLAVA
    # Default to BLIP for unknown models (safer, lighter)
    logger.warning(f"Unknown model name '{model_name}', defaulting to BLIP")
    return VLMModelType.BLIP


def _get_vlm_model_type_from_config() -> VLMModelType:
    """Get VLM model type from configuration"""
    try:
        settings = get_settings()
        model_name = settings.vlm_model_name
        return _map_model_name_to_type(model_name)
    except Exception as e:
        logger.warning(f"Failed to get VLM model type from config: {e}, defaulting to BLIP")
        return VLMModelType.BLIP


# Generic/low-quality description patterns to detect and filter
GENERIC_PATTERNS = [
    r"^a picture of",
    r"^an image of",
    r"^photo of",
    r"^image of",
    r"^picture of",
    r"^this is a",
    r"^the image shows",
    r"^the picture shows",
    r"^there is a",
    r"^there are",
    r"^scene contains?",
    r"^image contains?",
    r"^various objects?",
    r"^different objects?",
    r"^some objects?",
]

HALLUCINATION_PATTERNS = [
    r"(\b\w+\b)\s+\1\s+\1",  # Three repeated words
    r"(\b\w{1,3}\b\s*){10,}",  # Too many short words (gibberish)
]

MIN_DESCRIPTION_LENGTH = 10
MAX_DESCRIPTION_LENGTH = 500  # Increased for VLM responses


class VLMService:
    """Service for Vision-Language Model scene description with multiple model support"""

    def __init__(
        self,
        model_type: VLMModelType | None = None,
        model_name: str | None = None,
        max_new_tokens: int | None = None,
        device: str | None = None,
        load_in_8bit: bool = False,
        load_in_4bit: bool = False
    ):
        """
        Initialize the VLM service

        Args:
            model_type: Type of VLM model to use (defaults to config setting)
            model_name: Override model name (uses default for type or config if not provided)
            max_new_tokens: Override max tokens (uses default for type if not provided)
            device: Device to run on ('cuda', 'cpu', or None for auto)
            load_in_8bit: Use 8-bit quantization (requires bitsandbytes)
            load_in_4bit: Use 4-bit quantization (requires bitsandbytes)
        """
        # Use config default if model_type not specified
        if model_type is None:
            model_type = _get_vlm_model_type_from_config()

        self.model_type = model_type
        self.config = VLM_MODEL_CONFIGS[model_type]

        # If no model_name provided and this is the default model type from config,
        # use the model name from config
        if model_name is None:
            try:
                settings = get_settings()
                # Only use config model name if it matches this model type
                config_model_type = _get_vlm_model_type_from_config()
                if config_model_type == model_type:
                    model_name = settings.vlm_model_name
            except Exception as e:
                logger.debug(f"Could not get config model name: {e}")

        # Override config with provided values
        if model_name:
            self.config["model_name"] = model_name
        if max_new_tokens:
            self.config["max_new_tokens"] = max_new_tokens

        # Read local model path from config
        try:
            settings = get_settings()
            if settings.vlm_local_model_path:
                self.config["local_model_path"] = settings.vlm_local_model_path
        except Exception as e:
            logger.debug(f"Could not get local model path from config: {e}")

        self.max_new_tokens = self.config["max_new_tokens"]
        self._model = None
        self._processor = None
        self._model_loaded = False
        self._device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self._load_in_8bit = load_in_8bit
        self._load_in_4bit = load_in_4bit

        # Performance tracking
        self.processing_times = []
        self.description_count = 0
        self.last_description = ""
        self.generation_entropies = []
        self.quality_scores = []
        self.fallback_count = 0
        self.model_load_time = 0.0

        logger.info(f"VLMService initialized with {model_type.value}: {self.config['model_name']}, "
                   f"device: {self._device}, 8bit: {load_in_8bit}, 4bit: {load_in_4bit}, "
                   f"local_path: {self.config.get('local_model_path', 'none')}")

    def _initialize_model(self):
        """Lazy-load the Vision-Language Model with local path support, network fallback, and timeout"""
        if self._model_loaded:
            return

        # Get timeout from config
        try:
            settings = get_settings()
            load_timeout = settings.vlm_load_timeout
        except Exception:
            load_timeout = 120  # Default 2 minutes

        def _load_model():
            """Inner function to load model - runs in thread pool with timeout"""
            model_name = self.config["model_name"]

            # Check for local model path override (for offline/development use)
            local_model_path = self.config.get("local_model_path")
            use_local_only = False

            if local_model_path and os.path.exists(local_model_path):
                logger.info(f"Using local model from: {local_model_path}")
                model_name = local_model_path
                use_local_only = True
            elif local_model_path:
                logger.warning(f"Local model path not found: {local_model_path}, falling back to HF")

            # Load processor
            try:
                self._processor = AutoProcessor.from_pretrained(
                    model_name,
                    local_files_only=use_local_only,
                    use_fast=True
                )
            except Exception as e:
                if use_local_only:
                    raise
                logger.warning(f"Failed to load processor from HF, trying local cache: {e}")
                self._processor = AutoProcessor.from_pretrained(model_name, local_files_only=True)

            # Configure model loading
            model_kwargs = {
                "torch_dtype": torch.float16 if self._device == "cuda" else torch.float32,
                "low_cpu_mem_usage": True,
            }

            if self._load_in_4bit:
                try:
                    from transformers import BitsAndBytesConfig
                    model_kwargs["quantization_config"] = BitsAndBytesConfig(
                        load_in_4bit=True,
                        bnb_4bit_compute_dtype=torch.float16,
                        bnb_4bit_use_double_quant=True,
                        bnb_4bit_quant_type="nf4"
                    )
                    logger.info("Using 4-bit quantization")
                except ImportError:
                    logger.warning("bitsandbytes not available, falling back to full precision")

            elif self._load_in_8bit:
                try:
                    from transformers import BitsAndBytesConfig
                    model_kwargs["quantization_config"] = BitsAndBytesConfig(load_in_8bit=True)
                    logger.info("Using 8-bit quantization")
                except ImportError:
                    logger.warning("bitsandbytes not available, falling back to full precision")

            # Load model
            model_class = self.config.get("model_class", "AutoModelForCausalLM")
            try:
                if model_class == "BlipForConditionalGeneration":
                    self._model = BlipForConditionalGeneration.from_pretrained(
                        model_name, **model_kwargs, local_files_only=use_local_only
                    )
                else:
                    self._model = AutoModelForCausalLM.from_pretrained(
                        model_name, **model_kwargs, local_files_only=use_local_only
                    )
            except Exception as e:
                if use_local_only:
                    raise
                logger.warning(f"Failed to load model from HF, trying local cache: {e}")
                if model_class == "BlipForConditionalGeneration":
                    self._model = BlipForConditionalGeneration.from_pretrained(
                        model_name, **model_kwargs, local_files_only=True
                    )
                else:
                    self._model = AutoModelForCausalLM.from_pretrained(
                        model_name, **model_kwargs, local_files_only=True
                    )

            # Move to device
            if not (self._load_in_4bit or self._load_in_8bit):
                self._model = self._model.to(self._device)
            self._model.eval()

        try:
            logger.info(f"Loading VLM model ({self.model_type.value}) with {load_timeout}s timeout...")
            start_time = time.time()

            # Run model loading in thread pool with timeout
            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(_load_model)
                future.result(timeout=load_timeout)

            self.model_load_time = time.time() - start_time
            logger.info(f"VLM model ({self.model_type.value}) loaded successfully in {self.model_load_time:.2f} seconds")
            self._model_loaded = True

        except concurrent.futures.TimeoutError:
            logger.error(f"VLM model loading timed out after {load_timeout} seconds")
            self._model_loaded = False
            logger.warning("VLM model unavailable (timeout), will use fallback descriptions")
        except Exception as e:
            logger.error(f"Failed to load VLM model ({self.model_type.value}): {e}")
            self._model_loaded = False
            # Don't raise - allow fallback to template/static descriptions
            logger.warning("VLM model unavailable, will use fallback descriptions")

    def _preprocess_image(self, image: np.ndarray) -> Image.Image:
        """Preprocess OpenCV image for VLM input"""
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(rgb_image)
        return pil_image

    def _is_generic_description(self, description: str) -> bool:
        """Check if description is generic/low-quality"""
        desc_lower = description.lower().strip()
        for pattern in GENERIC_PATTERNS:
            if re.search(pattern, desc_lower):
                return True
        return False

    def _has_hallucination(self, description: str) -> bool:
        """Check for hallucination patterns"""
        for pattern in HALLUCINATION_PATTERNS:
            if re.search(pattern, description, re.IGNORECASE):
                return True
        return False

    def _calculate_token_entropy(self, outputs) -> float:
        """Calculate token entropy as confidence proxy"""
        try:
            if not hasattr(outputs, 'scores') or not outputs.scores:
                return 1.0

            entropies = []
            for score in outputs.scores:
                probs = torch.softmax(score[0], dim=-1)
                entropy = -torch.sum(probs * torch.log(probs + 1e-10))
                entropies.append(entropy.item())

            return sum(entropies) / len(entropies) if entropies else 1.0
        except Exception:
            return 1.0

    def _build_conversation_prompt(self, detections: list[dict] | None = None) -> str:
        """Build conversation prompt for VLM models that support it"""
        if not self.config.get("supports_conversation", False):
            return ""

        # System prompt for assistive AI
        system_prompt = (
            "You are an AI assistant for visually impaired users. "
            "Describe the scene clearly and concisely, focusing on: "
            "1. Key objects and their locations "
            "2. Potential hazards or obstacles "
            "3. Text/signs visible "
            "4. Overall scene context. "
            "Be specific about distances and directions when possible."
        )

        # Add detection context if available
        detection_context = ""
        if detections:
            det_summary = []
            for d in detections[:5]:  # Top 5 detections
                det_summary.append(f"{d.get('label', 'object')} at {d.get('distance', 0):.1f}m {d.get('direction', 'center')}")
            detection_context = f"\nDetected objects: {', '.join(det_summary)}"

        # Build conversation format (LLaVA style)
        if "llava" in self.config["model_name"].lower():
            return (
                f"A chat between a curious user and an artificial intelligence assistant. "
                f"The assistant gives helpful, detailed, and polite answers to the user's questions.\n\n"
                f"USER: <image>\n{system_prompt}{detection_context}\nPlease describe this scene for a visually impaired person.\nASSISTANT:"
            )

        return system_prompt + detection_context

    def describe_scene(self, image: np.ndarray, detections: list[dict] | None = None) -> dict[str, Any]:
        """
        Generate scene description from an image with quality assessment

        Args:
            image: Input image as numpy array (BGR format)
            detections: Optional list of object detections for context/fallback

        Returns:
            Dict with description, quality metrics, and fallback info
        """
        # Initialize model if not already loaded
        if not self._model_loaded:
            self._initialize_model()

        # Try primary VLM model
        if self._model_loaded:
            try:
                result = self._generate_vlm_description(image, detections)
                if self._is_quality_acceptable(result):
                    result["source"] = self.model_type.value
                    result["fallback"] = False
                    self.quality_scores.append(result.get("quality_score", 0))
                    return result
                logger.warning(f"VLM description failed quality check: {result.get('quality_issues', [])}")
                self.fallback_count += 1
            except Exception as e:
                logger.error(f"VLM generation failed: {e}")
                self.fallback_count += 1

        # Fallback 1: Template-based from detections
        if detections:
            template_desc = self._generate_template_description(detections)
            return {
                "description": template_desc,
                "source": "template",
                "fallback": True,
                "quality_score": 0.7,
                "generation_time_ms": 0,
                "quality_issues": ["vlm_failed"]
            }

        # Fallback 2: Static message
        self.fallback_count += 1
        return {
            "description": "Scene description temporarily unavailable",
            "source": "static",
            "fallback": True,
            "quality_score": 0.0,
            "generation_time_ms": 0,
            "quality_issues": ["all_methods_failed"]
        }

    def _generate_vlm_description(self, image: np.ndarray, detections: list[dict] | None = None) -> dict[str, Any]:
        """Generate description using VLM model with quality metrics"""
        pil_image = self._preprocess_image(image)

        start_time = time.time()

        # Prepare inputs based on model type
        if self.model_type == VLMModelType.BLIP:
            inputs = self._processor(images=pil_image, return_tensors="pt")
        else:
            # LLaVA-style models
            prompt = self._build_conversation_prompt(detections)
            inputs = self._processor(
                text=prompt,
                images=pil_image,
                return_tensors="pt",
                padding=True
            )

        inputs = {k: v.to(self._device) for k, v in inputs.items()}

        with torch.no_grad():
            # Remove pad_token_id from inputs if present (processor may add it)
            # to avoid "multiple values for keyword argument 'pad_token_id'" error
            inputs.pop("pad_token_id", None)

            generate_kwargs = {
                "max_new_tokens": self.max_new_tokens,
                "do_sample": False,  # Deterministic for consistency
                "return_dict_in_generate": True,
                "output_scores": True,
            }
            # Add pad_token_id only for LLaVA-style models (decoder-only/causal LM)
            # BLIP is encoder-decoder and doesn't need pad_token_id for generation
            if self.model_type != VLMModelType.BLIP:
                if hasattr(self._processor, 'tokenizer') and self._processor.tokenizer is not None:
                    generate_kwargs["pad_token_id"] = self._processor.tokenizer.eos_token_id

            outputs = self._model.generate(**inputs, **generate_kwargs)

        # Decode response
        if self.model_type == VLMModelType.BLIP:
            description = self._processor.decode(outputs.sequences[0], skip_special_tokens=True).strip()
        else:
            # For LLaVA, decode only the new tokens
            input_len = inputs['input_ids'].shape[1]
            new_tokens = outputs.sequences[0][input_len:]
            description = self._processor.decode(new_tokens, skip_special_tokens=True).strip()

        generation_time = time.time() - start_time

        # Calculate quality metrics
        token_entropy = self._calculate_token_entropy(outputs)
        self.generation_entropies.append(token_entropy)
        if len(self.generation_entropies) > 30:
            self.generation_entropies.pop(0)

        quality_issues = []
        if not description or len(description) < MIN_DESCRIPTION_LENGTH:
            quality_issues.append("too_short")
        elif len(description) > MAX_DESCRIPTION_LENGTH:
            quality_issues.append("too_long")
        if self._is_generic_description(description):
            quality_issues.append("generic")
        if self._has_hallucination(description):
            quality_issues.append("hallucination")

        # Handle empty description
        if not description or len(description) < 5:
            description = "Scene contains various objects and elements"
            quality_issues.append("empty_fallback")

        # Update performance metrics
        self.processing_times.append(generation_time)
        if len(self.processing_times) > 30:
            self.processing_times.pop(0)

        self.description_count += 1
        self.last_description = description

        quality_score = self._calculate_quality_score(quality_issues, token_entropy, generation_time)

        logger.debug(
            f"VLM ({self.model_type.value}) description generated in {generation_time:.2f}s: "
            f"'{description[:50]}...' (entropy: {token_entropy:.3f}, score: {quality_score:.2f}, "
            f"issues: {quality_issues})"
        )

        return {
            "description": description,
            "generation_time_ms": generation_time * 1000,
            "token_entropy": token_entropy,
            "quality_issues": quality_issues,
            "quality_score": quality_score
        }

    def _calculate_quality_score(self, quality_issues: list[str], token_entropy: float, generation_time: float) -> float:
        """Calculate overall quality score (0-1)"""
        score = 1.0

        issue_penalties = {
            "too_short": 0.3,
            "too_long": 0.1,
            "generic": 0.4,
            "hallucination": 0.5,
            "empty_fallback": 0.6
        }
        for issue in quality_issues:
            score -= issue_penalties.get(issue, 0.2)

        # Penalize high entropy (uncertain generation)
        entropy_penalty = min(0.3, max(0, (token_entropy - 0.5) / 5.0))
        score -= entropy_penalty

        # Bonus for faster generation (more confident)
        time_bonus = min(0.1, max(0, (2.0 - generation_time) * 0.05))
        score += time_bonus

        return max(0.0, min(1.0, score))

    def _is_quality_acceptable(self, result: dict[str, Any]) -> bool:
        """Check if VLM result meets minimum quality threshold"""
        return (
            result.get("quality_score", 0) >= 0.4 and
            "empty_fallback" not in result.get("quality_issues", []) and
            "hallucination" not in result.get("quality_issues", [])
        )

    def _generate_template_description(self, detections: list[dict]) -> str:
        """Generate description from object detections (template fallback)"""
        if not detections:
            return "No objects detected in scene"

        # Group by label and find closest
        by_label = {}
        for det in detections:
            label = det.get("label", "object")
            distance = det.get("distance", 0)
            direction = det.get("direction", "center")
            if label not in by_label or distance < by_label[label]["distance"]:
                by_label[label] = {"distance": distance, "direction": direction, "count": by_label.get(label, {}).get("count", 0) + 1}
            else:
                by_label[label]["count"] = by_label[label].get("count", 0) + 1

        # Build description
        parts = []
        for label, info in sorted(by_label.items(), key=lambda x: x[1]["distance"]):
            count = info.get("count", 1)
            dist = info["distance"]
            direction = info["direction"]
            if count > 1:
                parts.append(f"{count} {label}s at {dist:.1f}m {direction}")
            else:
                parts.append(f"{label} at {dist:.1f}m {direction}")

        return "Scene contains: " + "; ".join(parts) + "."

    def get_performance_stats(self) -> dict[str, Any]:
        """Get current performance statistics"""
        stats = {
            'model_type': self.model_type.value,
            'model_name': self.config["model_name"],
            'model_load_time_sec': self.model_load_time,
            'descriptions_generated': self.description_count,
            'fallback_count': self.fallback_count,
            'fallback_rate': self.fallback_count / max(self.description_count, 1),
            'last_description': self.last_description,
            'device': self._device,
            'quantization': '4bit' if self._load_in_4bit else ('8bit' if self._load_in_8bit else 'none')
        }

        if self.processing_times:
            stats['avg_processing_time_ms'] = (sum(self.processing_times) / len(self.processing_times)) * 1000
            stats['min_processing_time_ms'] = min(self.processing_times) * 1000
            stats['max_processing_time_ms'] = max(self.processing_times) * 1000
            stats['p95_processing_time_ms'] = sorted(self.processing_times)[int(len(self.processing_times) * 0.95)] * 1000

        if self.generation_entropies:
            stats['avg_token_entropy'] = sum(self.generation_entropies) / len(self.generation_entropies)

        if self.quality_scores:
            stats['avg_quality_score'] = sum(self.quality_scores) / len(self.quality_scores)
            stats['min_quality_score'] = min(self.quality_scores)

        return stats

    def warm_up(self):
        """Run a warm-up inference to avoid latency on first real request"""
        if not self._model_loaded:
            self._initialize_model()

        dummy_image = np.zeros((480, 640, 3), dtype=np.uint8)
        try:
            self.describe_scene(dummy_image)
            logger.info(f"VLM ({self.model_type.value}) model warm-up completed")
        except Exception as e:
            logger.warning(f"VLM warm-up failed: {e}")


# Singleton instances per model type
_vlm_services: dict[VLMModelType, VLMService] = {}
_vlm_services_lock = threading.Lock()


def get_vlm_service(
    model_type: VLMModelType | None = None,
    model_name: str | None = None,
    max_new_tokens: int | None = None,
    device: str | None = None,
    load_in_8bit: bool = False,
    load_in_4bit: bool = False
) -> VLMService:
    """
    Get or create the singleton VLM service instance for the given model type

    Args:
        model_type: Type of VLM model to use (defaults to config setting)
        model_name: Override model name
        max_new_tokens: Override max tokens
        device: Device to run on
        load_in_8bit: Use 8-bit quantization
        load_in_4bit: Use 4-bit quantization

    Returns:
        VLMService instance
    """
    # Use config default if model_type not specified
    if model_type is None:
        model_type = _get_vlm_model_type_from_config()

    if model_type not in _vlm_services:
        with _vlm_services_lock:
            if model_type not in _vlm_services:
                _vlm_services[model_type] = VLMService(
                    model_type=model_type,
                    model_name=model_name,
                    max_new_tokens=max_new_tokens,
                    device=device,
                    load_in_8bit=load_in_8bit,
                    load_in_4bit=load_in_4bit
                )
    return _vlm_services[model_type]


def reset_vlm_service(model_type: VLMModelType | None = None) -> None:
    """Reset the singleton instance(s) (useful for config reload or testing).

    Args:
        model_type: Specific model type to reset, or None to reset all.
    """
    global _vlm_services
    with _vlm_services_lock:
        if model_type is None:
            _vlm_services.clear()
        elif model_type in _vlm_services:
            del _vlm_services[model_type]


def list_available_models() -> dict[str, dict]:
    """List all available VLM model configurations"""
    return {k.value: v for k, v in VLM_MODEL_CONFIGS.items()}