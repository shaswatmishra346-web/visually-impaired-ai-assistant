"""
OCR Service
Handles optical character recognition using EasyOCR with enhancements for accuracy
Supports language model post-processing, adaptive thresholding, and benchmark validation
"""

import logging
import re
import threading
import time
from dataclasses import dataclass
from typing import Any

import cv2
import easyocr
import numpy as np

# Optional imports for language model post-processing
try:
    import torch
    from transformers import AutoModelForMaskedLM, AutoTokenizer, pipeline
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    torch = None

logger = logging.getLogger(__name__)


@dataclass
class OCRBenchmarkResult:
    """Results from OCR benchmark validation"""
    cer: float  # Character Error Rate
    wer: float  # Word Error Rate
    accuracy: float
    total_samples: int
    passed_threshold: bool
    details: dict[str, Any]


class LanguageModelPostProcessor:
    """
    Language model-based post-processor for OCR correction.
    Uses masked language modeling (BERT-style) to correct OCR errors based on context.
    """

    def __init__(
        self,
        model_name: str = "distilbert-base-uncased",
        device: str | None = None,
        max_length: int = 512,
        confidence_threshold: float = 0.3
    ):
        """
        Initialize the language model post-processor.

        Args:
            model_name: HuggingFace model name for masked LM
            device: Device to run on ('cuda', 'cpu', or None for auto)
            max_length: Maximum sequence length
            confidence_threshold: Minimum confidence to apply MLM corrections
        """
        self.model_name = model_name
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.max_length = max_length
        self.confidence_threshold = confidence_threshold
        self._model = None
        self._tokenizer = None
        self._fill_mask = None
        self._initialized = False

        if not TRANSFORMERS_AVAILABLE:
            logger.warning("Transformers not available, language model post-processing disabled")
            return

        logger.info(f"LanguageModelPostProcessor configured with {model_name} on {self.device}")

    def _initialize(self):
        """Lazy-load the language model"""
        if self._initialized:
            return

        try:
            logger.info(f"Loading language model {self.model_name}...")
            self._tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self._model = AutoModelForMaskedLM.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                low_cpu_mem_usage=True
            )
            self._model.to(self.device)
            self._model.eval()

            # Create fill-mask pipeline for easy usage
            self._fill_mask = pipeline(
                "fill-mask",
                model=self._model,
                tokenizer=self._tokenizer,
                device=0 if self.device == "cuda" else -1,
                top_k=5
            )

            self._initialized = True
            logger.info(f"Language model loaded successfully on {self.device}")
        except Exception as e:
            logger.error(f"Failed to load language model: {e}")
            self._initialized = False

    def correct_text(self, text: str, context: str | None = None) -> tuple[str, float]:
        """
        Correct OCR text using masked language modeling.

        Args:
            text: OCR text to correct
            context: Optional surrounding context for better corrections

        Returns:
            Tuple of (corrected_text, confidence_score)
        """
        if not self._initialized or not TRANSFORMERS_AVAILABLE:
            return text, 0.0

        if not text or len(text.strip()) < 2:
            return text, 0.0

        try:
            # For short texts, use direct correction with context
            # For longer texts, we might need to split and process chunks

            # Build input with context if available
            if context:
                # Insert [MASK] where the text should be
                full_text = f"{context} [MASK] {text}"
            else:
                full_text = f"[MASK] {text}"

            # Get predictions
            predictions = self._fill_mask(full_text)

            if predictions and len(predictions) > 0:
                best_prediction = predictions[0]
                corrected = best_prediction['token_str'].strip()
                confidence = best_prediction['score']

                # Only apply correction if confidence is high enough
                if confidence >= self.confidence_threshold:
                    logger.debug(f"LM corrected '{text}' -> '{corrected}' (confidence: {confidence:.3f})")
                    return corrected, confidence

            return text, 0.0

        except Exception as e:
            logger.warning(f"Language model correction failed for '{text}': {e}")
            return text, 0.0

    def correct_batch(self, texts: list[str], contexts: list[str] | None = None) -> list[tuple[str, float]]:
        """Correct multiple texts in batch."""
        if contexts is None:
            contexts = [None] * len(texts)

        results = []
        for text, context in zip(texts, contexts):
            corrected, conf = self.correct_text(text, context)
            results.append((corrected, conf))
        return results


class AdaptiveThresholdManager:
    """
    Manages adaptive confidence thresholds for OCR based on image characteristics
    and historical performance.
    """

    def __init__(
        self,
        base_threshold: float = 0.5,
        min_threshold: float = 0.2,
        max_threshold: float = 0.8,
        adaptation_rate: float = 0.1
    ):
        self.base_threshold = base_threshold
        self.min_threshold = min_threshold
        self.max_threshold = max_threshold
        self.adaptation_rate = adaptation_rate
        self.current_threshold = base_threshold

        # Statistics for adaptation
        self.recent_acceptances = []
        self.recent_rejections = []
        self.max_history = 100

    def get_threshold(self, image_stats: dict[str, float] | None = None) -> float:
        """
        Get adaptive threshold based on image statistics.

        Args:
            image_stats: Dict with image characteristics (brightness, contrast, noise, etc.)

        Returns:
            Adaptive confidence threshold
        """
        threshold = self.current_threshold

        if image_stats:
            # Adjust based on image quality
            brightness = image_stats.get('brightness', 128) / 255.0
            contrast = image_stats.get('contrast', 0.5)
            noise = image_stats.get('noise', 0.1)

            # Lower threshold for darker/low contrast images
            if brightness < 0.3:
                threshold -= 0.1
            elif brightness > 0.8:
                threshold += 0.05

            if contrast < 0.3:
                threshold -= 0.1
            elif contrast > 0.7:
                threshold += 0.05

            # Higher threshold for noisy images
            if noise > 0.3:
                threshold += 0.1

        # Clamp to bounds
        return max(self.min_threshold, min(self.max_threshold, threshold))

    def update_from_results(self, results: list[dict], ground_truth: list[str] | None = None):
        """
        Update threshold based on recent results and optional ground truth.

        Args:
            results: List of OCR results with confidence scores
            ground_truth: Optional ground truth texts for validation
        """
        if ground_truth:
            # Calculate actual CER/WER and adjust threshold
            correct = 0
            total = 0
            for i, (result, gt) in enumerate(zip(results, ground_truth)):
                if i < len(results) and 'text' in result:
                    total += 1
                    # Simple exact match for now
                    if result['text'].strip().lower() == gt.strip().lower():
                        correct += 1

            if total > 0:
                accuracy = correct / total
                # If accuracy is low, lower threshold to catch more
                # If accuracy is high, can raise threshold for precision
                if accuracy < 0.7:
                    self.current_threshold = max(
                        self.min_threshold,
                        self.current_threshold - self.adaptation_rate
                    )
                elif accuracy > 0.9:
                    self.current_threshold = min(
                        self.max_threshold,
                        self.current_threshold + self.adaptation_rate
                    )

        # Track acceptance/rejection rates
        for result in results:
            conf = result.get('confidence', 0)
            if conf >= self.current_threshold:
                self.recent_acceptances.append(conf)
            else:
                self.recent_rejections.append(conf)

        # Trim history
        if len(self.recent_acceptances) > self.max_history:
            self.recent_acceptances = self.recent_acceptances[-self.max_history:]
        if len(self.recent_rejections) > self.max_history:
            self.recent_rejections = self.recent_rejections[-self.max_history:]

    def get_stats(self) -> dict[str, Any]:
        """Get threshold manager statistics."""
        return {
            'current_threshold': self.current_threshold,
            'base_threshold': self.base_threshold,
            'acceptance_rate': len(self.recent_acceptances) / max(len(self.recent_acceptances) + len(self.recent_rejections), 1),
            'avg_accepted_confidence': sum(self.recent_acceptances) / max(len(self.recent_acceptances), 1) if self.recent_acceptances else 0,
            'avg_rejected_confidence': sum(self.recent_rejections) / max(len(self.recent_rejections), 1) if self.recent_rejections else 0,
        }


class OCRService:
    """Service for optical character recognition with accuracy enhancements"""

    def __init__(
        self,
        languages: list[str] | None = None,
        gpu: bool = False,
        confidence_threshold: float = 0.5,
        enable_postprocessing: bool = True,
        enable_lm_postprocessing: bool = False,
        lm_model_name: str = "distilbert-base-uncased",
        adaptive_threshold: bool = False,
        adaptive_threshold_config: dict | None = None
    ):
        """
        Initialize the OCR service

        Args:
            languages: List of language codes to recognize
            gpu: Whether to use GPU acceleration
            confidence_threshold: Minimum confidence for text detection
            enable_postprocessing: Whether to apply rule-based text post-processing
            enable_lm_postprocessing: Whether to enable language model post-processing
            lm_model_name: HuggingFace model name for language model post-processing
            adaptive_threshold: Whether to use adaptive confidence thresholding
            adaptive_threshold_config: Configuration for adaptive threshold manager
        """
        if languages is None:
            languages = ['en']
        self.languages = languages
        self.gpu = gpu
        self.confidence_threshold = confidence_threshold
        self.enable_postprocessing = enable_postprocessing
        self.enable_lm_postprocessing = enable_lm_postprocessing
        self.adaptive_threshold = adaptive_threshold
        self.reader = None
        self.processing_times = []
        self.text_count = 0
        self.last_results = []

        # Common OCR error corrections - only digit/letter confusions (regex patterns)
        # Compile digit patterns without IGNORECASE (digits don't have case)
        # Use negative lookbehind/lookahead for word boundaries (more reliable than \b)
        self.ocr_corrections_digit = {
            r'(?<!\w)0(?!\w)': 'O',  # standalone zero to capital O
            r'(?<!\w)O(?=\d)': '0',  # O followed by digit to zero (contextual)
            r'(?<!\w)1(?!\w)': 'I',  # standalone one to capital I
            r'(?<!\w)[lI](?!\w)': '1',  # lowercase L or I to one
            r'(?<!\w)5(?!\w)': 'S',  # standalone five to S
            r'(?<!\w)S(?=\d)': '5',  # S followed by digit to 5
            r'(?<!\w)8(?!\w)': 'B',  # standalone eight to B
            r'(?<!\w)B(?=\d)': '8',  # B followed by digit to 8
        }

        # Word corrections (case-insensitive) - EMPTY, all word corrections go through ocr_corrections_ci for case preservation
        self.ocr_corrections_word = {}

        # Case-insensitive word corrections (preserve original case pattern)
        self.ocr_corrections_ci = {
            'teh': 'the',
            'wth': 'with',
            'thc': 'the',
            'fr': 'for',
            'nm': 'name',
            'pls': 'please',
            'thx': 'thanks',
            'u': 'you',
            'r': 'are',
        }

        # Compile digit patterns without IGNORECASE (digits don't have case)
        self.correction_patterns_digit = [(re.compile(pattern), replacement)
                                          for pattern, replacement in self.ocr_corrections_digit.items()]
        # Compile word patterns with IGNORECASE
        self.correction_patterns_word = [(re.compile(pattern, re.IGNORECASE), replacement)
                                         for pattern, replacement in self.ocr_corrections_word.items()]

        # Initialize adaptive threshold manager
        if adaptive_threshold:
            config = adaptive_threshold_config or {}
            self.threshold_manager = AdaptiveThresholdManager(
                base_threshold=confidence_threshold,
                min_threshold=config.get('min_threshold', 0.2),
                max_threshold=config.get('max_threshold', 0.8),
                adaptation_rate=config.get('adaptation_rate', 0.1)
            )
        else:
            self.threshold_manager = None

        # Initialize language model post-processor
        if enable_lm_postprocessing and TRANSFORMERS_AVAILABLE:
            self.lm_postprocessor = LanguageModelPostProcessor(
                model_name=lm_model_name,
                device="cuda" if gpu and torch.cuda.is_available() else "cpu"
            )
        else:
            self.lm_postprocessor = None

        # Initialize the EasyOCR reader
        self._initialize_reader()

        logger.info(f"OCRService initialized with languages: {languages}, "
                   f"GPU: {gpu}, confidence threshold: {confidence_threshold}, "
                   f"postprocessing: {enable_postprocessing}, "
                   f"LM postprocessing: {enable_lm_postprocessing}, "
                   f"adaptive threshold: {adaptive_threshold}")

    def _initialize_reader(self):
        """Initialize the EasyOCR reader with GPU fallback"""
        try:
            self.reader = easyocr.Reader(self.languages, gpu=self.gpu, verbose=False)
            logger.info(f"EasyOCR reader initialized successfully (GPU: {self.gpu})")
        except Exception as e:
            # Check if it's a CUDA/GPU related error and we're trying to use GPU
            if self.gpu and ("cuda" in str(e).lower() or "gpu" in str(e).lower() or "cudnn" in str(e).lower()):
                logger.warning(f"GPU initialization failed, falling back to CPU: {e}")
                try:
                    self.gpu = False
                    self.reader = easyocr.Reader(self.languages, gpu=False, verbose=False)
                    logger.info("EasyOCR reader initialized successfully (CPU fallback)")
                except Exception as cpu_error:
                    logger.error(f"Failed to initialize EasyOCR reader on CPU: {cpu_error}")
                    raise
            else:
                logger.error(f"Failed to initialize EasyOCR reader: {e}")
                raise

    def _convert_numpy(self, obj):
        """
        Convert numpy types to native Python types for JSON serialization

        Args:
            obj: Object to convert

        Returns:
            Converted object with native Python types
        """
        if isinstance(obj, (list, tuple)):
            return [self._convert_numpy(item) for item in obj]
        elif isinstance(obj, dict):
            return {key: self._convert_numpy(value) for key, value in obj.items()}
        elif hasattr(obj, 'dtype') and hasattr(obj, 'ndim') and obj.ndim == 0:  # numpy 0-d arrays (scalars)
            val = obj.item()
            # Handle float32 precision - round to 6 decimal places to get clean values like 0.95
            if isinstance(val, float):
                return round(val, 6)
            return val
        elif hasattr(obj, 'tolist'):  # numpy arrays (including 1-d, 2-d, etc.)
            return obj.tolist()
        return obj

    def _apply_text_corrections(self, text: str) -> str:
        """
        Apply rule-based text corrections to fix common OCR errors

        Args:
            text: Raw OCR text

        Returns:
            Corrected text
        """
        if not self.enable_postprocessing or not text:
            return text

        corrected_text = text

        # Handle single-character corrections directly (exact match for standalone chars)
        single_char_corrections = {
            '0': 'O',
            '1': 'I',
            '5': 'S',
            '8': 'B',
        }
        if corrected_text in single_char_corrections:
            return single_char_corrections[corrected_text]

        # Apply digit/letter confusion patterns (no IGNORECASE needed for digits)
        for pattern, replacement in self.correction_patterns_digit:
            corrected_text = pattern.sub(replacement, corrected_text)

        # Apply word correction patterns (with IGNORECASE)
        for pattern, replacement in self.correction_patterns_word:
            corrected_text = pattern.sub(replacement, corrected_text)

        # Apply case-insensitive word corrections (preserve case pattern of original)
        for word, replacement in self.ocr_corrections_ci.items():
            # Match word boundaries case-insensitively
            pattern = re.compile(r'\b' + re.escape(word) + r'\b', re.IGNORECASE)
            def replace_preserving_case(match, repl=replacement):
                matched = match.group()
                # If original is all uppercase, return uppercase replacement
                if matched.isupper() or any(c.isupper() for c in matched):
                    return repl.upper()
                # If original is capitalized (first letter only), return capitalized replacement
                elif matched[0].isupper():
                    return repl.capitalize()
                # Otherwise return lowercase replacement
                else:
                    return repl.lower()
            corrected_text = pattern.sub(replace_preserving_case, corrected_text)

        # Additional heuristics
        # Fix repeated characters that are likely OCR errors (4+ repeats only to preserve acronyms)
        corrected_text = re.sub(r'([A-Z])\1{3,}', r'\1\1\1', corrected_text)  # Max 3 repeats for caps (preserves AAA, NNN)
        corrected_text = re.sub(r'([a-z])\1{4,}', r'\1\1', corrected_text)  # Max 2 repeats for lowercase

        # Fix common spacing issues
        corrected_text = re.sub(r'\s+', ' ', corrected_text)  # Multiple spaces to single
        corrected_text = corrected_text.strip()

        return corrected_text

    def _calculate_enhanced_confidence(self, original_confidence: float, text: str,
                                     corrected_text: str) -> float:
        """
        Calculate enhanced confidence score based on multiple factors

        Args:
            original_confidence: Original confidence from EasyOCR
            text: Original text
            corrected_text: Text after corrections

        Returns:
            Enhanced confidence score
        """
        # Start with original confidence
        enhanced_conf = original_confidence

        # Boost confidence if text was corrected and looks more plausible
        if text != corrected_text and len(corrected_text) >= 2 and corrected_text.isalpha():
            enhanced_conf = min(0.95, enhanced_conf + 0.1)

        # Adjust based on text length - very short or very long text might be less reliable
        text_len = len(corrected_text.strip())
        if text_len == 0:
            enhanced_conf *= 0.5  # Penalize empty text
        elif text_len < 2:
            enhanced_conf *= 0.8  # Slightly penalize very short text
            # Don't apply other boosts for very short text
            return max(0.0, min(1.0, enhanced_conf))
        elif text_len > 50:
            enhanced_conf *= 0.9  # Slightly penalize very long text (might be multiple lines merged)

        # Boost for alphanumeric text (common in signs, labels, etc.)
        if re.match(r'^[a-zA-Z0-9\s\-.,!?]+$', corrected_text):
            enhanced_conf = min(0.95, enhanced_conf + 0.05)

        # Reduce for text with too many special characters (might be noise)
        special_char_ratio = len(re.findall(r'[^a-zA-Z0-9\s]', corrected_text)) / max(len(corrected_text), 1)
        if special_char_ratio > 0.3:
            enhanced_conf *= (1.0 - special_char_ratio * 0.5)  # Reduce confidence

        return max(0.0, min(1.0, enhanced_conf))

    def _calculate_image_stats(self, image: np.ndarray) -> dict[str, float]:
        """Calculate image statistics for adaptive thresholding"""
        try:
            # Convert to grayscale for analysis
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image

            # Brightness (mean pixel value)
            brightness = float(np.mean(gray))

            # Contrast (standard deviation)
            contrast = float(np.std(gray) / 255.0)

            # Noise estimation (using Laplacian variance)
            laplacian = cv2.Laplacian(gray, cv2.CV_64F)
            noise = float(laplacian.var() / 10000.0)  # Normalize

            return {
                'brightness': brightness,
                'contrast': contrast,
                'noise': min(noise, 1.0)
            }
        except Exception:
            return {'brightness': 128.0, 'contrast': 0.5, 'noise': 0.1}

    def recognize_text(self, image: np.ndarray) -> list[dict[str, Any]]:
        """
        Recognize text in an image with accuracy enhancements

        Args:
            image: Input image as numpy array (BGR format)

        Returns:
            List of OCR result dictionaries with enhanced confidence and corrections
        """
        start_time = time.time()

        # Calculate image stats for adaptive thresholding
        image_stats = self._calculate_image_stats(image) if self.adaptive_threshold else None

        # Get adaptive threshold
        current_threshold = self.confidence_threshold
        if self.threshold_manager:
            current_threshold = self.threshold_manager.get_threshold(image_stats)

        try:
            # Run OCR
            # easyocr expects a numpy array (BGR format from cv2)
            raw_results = self.reader.readtext(image)

            # Format results with enhancements
            formatted_results = []
            for (bbox, text, confidence) in raw_results:
                # Apply confidence threshold (adaptive or fixed)
                if confidence >= current_threshold:
                    # Apply rule-based text corrections
                    corrected_text = self._apply_text_corrections(text)

                    # Apply language model post-processing if enabled
                    lm_confidence = 0.0
                    if self.lm_postprocessor and corrected_text and len(corrected_text) >= 2:
                        # Use surrounding texts as context (simplified)
                        lm_corrected, lm_confidence = self.lm_postprocessor.correct_text(corrected_text)
                        if lm_confidence > 0:
                            corrected_text = lm_corrected

                    # Calculate enhanced confidence
                    enhanced_confidence = self._calculate_enhanced_confidence(
                        confidence, text, corrected_text
                    )

                    # Boost confidence if LM correction was applied with high confidence
                    if lm_confidence > 0.5:
                        enhanced_confidence = min(0.98, enhanced_confidence + 0.15)

                    # Only include if enhanced confidence still meets threshold
                    if enhanced_confidence >= current_threshold:
                        # Convert bbox numpy types to native Python types
                        converted_bbox = self._convert_numpy(bbox)
                        formatted_results.append({
                            'bbox': converted_bbox,
                            'text': corrected_text,
                            'original_text': text,  # Keep original for debugging
                            'confidence': float(enhanced_confidence),
                            'original_confidence': float(confidence),
                            'text_length': len(corrected_text),
                            'was_corrected': text != corrected_text,
                            'lm_corrected': lm_confidence > 0,
                            'lm_confidence': float(lm_confidence)
                        })

            # Update adaptive threshold manager
            if self.threshold_manager:
                self.threshold_manager.update_from_results(formatted_results)

            # Update performance metrics
            end_time = time.time()
            processing_time_ms = (end_time - start_time) * 1000
            self.processing_times.append(processing_time_ms)
            if len(self.processing_times) > 30:  # Keep last 30 frames
                self.processing_times.pop(0)

            self.text_count += len(formatted_results)
            self.last_results = formatted_results

            logger.debug(f"OCR processed {len(raw_results)} raw detections, "
                        f"{len(formatted_results)} passed threshold, "
                        f"{sum(1 for r in formatted_results if r.get('was_corrected', False))} corrected, "
                        f"{sum(1 for r in formatted_results if r.get('lm_corrected', False))} LM-corrected")

            return formatted_results

        except Exception as e:
            logger.error(f"Error during OCR processing: {e}")
            return []

    def get_performance_stats(self) -> dict[str, Any]:
        """
        Get current performance statistics

        Returns:
            Dictionary with performance metrics
        """
        if not self.processing_times:
            return {
                'avg_processing_time_ms': 0,
                'texts_processed': 0,
                'total_processing_time_ms': sum(self.processing_times) if self.processing_times else 0,
                'correction_rate': 0.0
            }

        avg_time = sum(self.processing_times) / len(self.processing_times)
        correction_count = sum(1 for r in self.last_results if r.get('was_corrected', False))
        correction_rate = correction_count / max(len(self.last_results), 1)

        return {
            'avg_processing_time_ms': avg_time,
            'texts_processed': self.text_count,
            'total_processing_time_ms': sum(self.processing_times),
            'correction_rate': correction_rate,
            'last_results': self.last_results[:5] if self.last_results else []  # Keep last few for debugging
        }

    def update_confidence_threshold(self, threshold: float):
        """Update the confidence threshold for filtering detections"""
        self.confidence_threshold = max(0.0, min(1.0, threshold))
        if self.threshold_manager:
            self.threshold_manager.current_threshold = self.confidence_threshold
        logger.info(f"OCR confidence threshold updated to {self.confidence_threshold}")

    def set_postprocessing_enabled(self, enabled: bool):
        """Enable or disable text post-processing"""
        self.enable_postprocessing = enabled
        logger.info(f"OCR postprocessing {'enabled' if enabled else 'disabled'}")

    def set_lm_postprocessing_enabled(self, enabled: bool):
        """Enable or disable language model post-processing"""
        self.enable_lm_postprocessing = enabled
        logger.info(f"OCR LM postprocessing {'enabled' if enabled else 'disabled'}")

    def set_adaptive_threshold_enabled(self, enabled: bool):
        """Enable or disable adaptive thresholding"""
        self.adaptive_threshold = enabled
        logger.info(f"OCR adaptive threshold {'enabled' if enabled else 'disabled'}")

    def get_performance_stats(self) -> dict[str, Any]:
        """
        Get current performance statistics

        Returns:
            Dictionary with performance metrics
        """
        if not self.processing_times:
            return {
                'avg_processing_time_ms': 0,
                'texts_processed': 0,
                'total_processing_time_ms': sum(self.processing_times) if self.processing_times else 0,
                'correction_rate': 0.0
            }

        avg_time = sum(self.processing_times) / len(self.processing_times)
        correction_count = sum(1 for r in self.last_results if r.get('was_corrected', False))
        lm_correction_count = sum(1 for r in self.last_results if r.get('lm_corrected', False))
        correction_rate = correction_count / max(len(self.last_results), 1)
        lm_correction_rate = lm_correction_count / max(len(self.last_results), 1)

        stats = {
            'avg_processing_time_ms': avg_time,
            'texts_processed': self.text_count,
            'total_processing_time_ms': sum(self.processing_times),
            'correction_rate': correction_rate,
            'lm_correction_rate': lm_correction_rate,
            'last_results': self.last_results[:5] if self.last_results else [],
        }

        # Add adaptive threshold stats if enabled
        if self.threshold_manager:
            stats['threshold_manager'] = self.threshold_manager.get_stats()

        # Add LM post-processor status
        if self.lm_postprocessor:
            stats['lm_postprocessor'] = {
                'enabled': True,
                'model_name': self.lm_postprocessor.model_name,
                'initialized': self.lm_postprocessor._initialized,
                'device': self.lm_postprocessor.device
            }
        else:
            stats['lm_postprocessor'] = {'enabled': False}

        return stats

    def validate_against_ground_truth(
        self,
        images: list[np.ndarray],
        ground_truths: list[list[str]]
    ) -> OCRBenchmarkResult:
        """
        Validate OCR performance against ground truth texts to compute CER/WER.

        Args:
            images: List of input images
            ground_truths: List of lists of ground truth text strings for each image

        Returns:
            OCRBenchmarkResult with CER, WER, and accuracy metrics
        """
        import Levenshtein

        total_chars = 0
        total_char_errors = 0
        total_words = 0
        total_word_errors = 0
        correct_images = 0

        for image, gt_texts in zip(images, ground_truths):
            # Run OCR on image
            results = self.recognize_text(image)
            pred_texts = [r['text'] for r in results]

            # Match predictions to ground truth (simple approach - match by order)
            # For more robust matching, could use bbox overlap or text similarity
            for pred, gt in zip(pred_texts, gt_texts):
                # Character Error Rate
                cer = Levenshtein.distance(pred, gt) / max(len(gt), 1)
                total_char_errors += Levenshtein.distance(pred, gt)
                total_chars += len(gt)

                # Word Error Rate
                pred_words = pred.split()
                gt_words = gt.split()
                wer = Levenshtein.distance(pred_words, gt_words) / max(len(gt_words), 1)
                total_word_errors += Levenshtein.distance(pred_words, gt_words)
                total_words += len(gt_words)

            # Image-level accuracy (all texts correct)
            if len(pred_texts) == len(gt_texts):
                all_correct = all(p.strip().lower() == g.strip().lower()
                                 for p, g in zip(pred_texts, gt_texts))
                if all_correct:
                    correct_images += 1

        cer = total_char_errors / max(total_chars, 1)
        wer = total_word_errors / max(total_words, 1)
        accuracy = correct_images / max(len(images), 1)

        # CER target is 5%
        passed = cer <= 0.05

        return OCRBenchmarkResult(
            cer=cer,
            wer=wer,
            accuracy=accuracy,
            total_samples=len(images),
            passed_threshold=passed,
            details={
                'total_chars': total_chars,
                'total_char_errors': total_char_errors,
                'total_words': total_words,
                'total_word_errors': total_word_errors,
                'correct_images': correct_images,
                'target_cer': 0.05
            }
        )

    def create_benchmark_dataset(
        self,
        image_dir: str,
        gt_file: str,
        output_file: str
    ) -> dict[str, Any]:
        """
        Create a benchmark dataset from images and ground truth file.

        Args:
            image_dir: Directory containing images
            gt_file: Path to ground truth file (JSON with image->texts mapping)
            output_file: Path to save benchmark results

        Returns:
            Dictionary with benchmark creation results
        """
        import json
        import os

        try:
            with open(gt_file, 'r') as f:
                ground_truth_data = json.load(f)

            images = []
            ground_truths = []
            missing = []

            for image_name, gt_texts in ground_truth_data.items():
                image_path = os.path.join(image_dir, image_name)
                if os.path.exists(image_path):
                    img = cv2.imread(image_path)
                    if img is not None:
                        images.append(img)
                        ground_truths.append(gt_texts)
                    else:
                        missing.append(image_name)
                else:
                    missing.append(image_name)

            if not images:
                return {'success': False, 'error': 'No valid images found', 'missing': missing}

            result = self.validate_against_ground_truth(images, ground_truths)

            # Save results
            output_data = {
                'cer': result.cer,
                'wer': result.wer,
                'accuracy': result.accuracy,
                'total_samples': result.total_samples,
                'passed_threshold': result.passed_threshold,
                'details': result.details,
                'missing_images': missing
            }

            with open(output_file, 'w') as f:
                json.dump(output_data, f, indent=2)

            return {'success': True, 'results': output_data}

        except Exception as e:
            logger.error(f"Benchmark creation failed: {e}")
            return {'success': False, 'error': str(e)}


# Singleton instance for reuse with thread safety
_ocr_service = None
_ocr_service_lock = threading.Lock()


def get_ocr_service(
    languages: list[str] | None = None,
    gpu: bool = False,
    confidence_threshold: float = 0.5,
    enable_postprocessing: bool = True,
    enable_lm_postprocessing: bool = False,
    lm_model_name: str = "distilbert-base-uncased",
    adaptive_threshold: bool = False,
    adaptive_threshold_config: dict | None = None
) -> OCRService:
    """
    Get or create the singleton OCR service instance

    Args:
        languages: List of language codes
        gpu: Whether to use GPU acceleration
        confidence_threshold: Minimum confidence for text detection
        enable_postprocessing: Whether to apply rule-based text post-processing
        enable_lm_postprocessing: Whether to enable language model post-processing
        lm_model_name: HuggingFace model name for language model post-processing
        adaptive_threshold: Whether to use adaptive confidence thresholding
        adaptive_threshold_config: Configuration for adaptive threshold manager

    Returns:
        OCRService instance
    """
    global _ocr_service
    if _ocr_service is None:
        with _ocr_service_lock:
            if _ocr_service is None:  # Double-checked locking
                if languages is None:
                    languages = ['en']
                _ocr_service = OCRService(
                    languages=languages,
                    gpu=gpu,
                    confidence_threshold=confidence_threshold,
                    enable_postprocessing=enable_postprocessing,
                    enable_lm_postprocessing=enable_lm_postprocessing,
                    lm_model_name=lm_model_name,
                    adaptive_threshold=adaptive_threshold,
                    adaptive_threshold_config=adaptive_threshold_config
                )
    return _ocr_service