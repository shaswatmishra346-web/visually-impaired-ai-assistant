"""
OCR Service
Handles optical character recognition using EasyOCR with enhancements for accuracy
"""

import logging
import re
import threading
import time
from typing import Any

import easyocr
import numpy as np

logger = logging.getLogger(__name__)


class OCRService:
    """Service for optical character recognition with accuracy enhancements"""

    def __init__(self, languages: list[str] | None = None,
                 gpu: bool = False,
                 confidence_threshold: float = 0.5,
                 enable_postprocessing: bool = True):
        """
        Initialize the OCR service

        Args:
            languages: List of language codes to recognize
            gpu: Whether to use GPU acceleration
            confidence_threshold: Minimum confidence for text detection
            enable_postprocessing: Whether to apply text post-processing for accuracy
        """
        if languages is None:
            languages = ['en']
        self.languages = languages
        self.gpu = gpu
        self.confidence_threshold = confidence_threshold
        self.enable_postprocessing = enable_postprocessing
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

        # Initialize the EasyOCR reader
        self._initialize_reader()

        logger.info(f"OCRService initialized with languages: {languages}, "
                   f"GPU: {gpu}, confidence threshold: {confidence_threshold}, "
                   f"postprocessing: {enable_postprocessing}")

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

    def recognize_text(self, image: np.ndarray) -> list[dict[str, Any]]:
        """
        Recognize text in an image with accuracy enhancements

        Args:
            image: Input image as numpy array (BGR format)

        Returns:
            List of OCR result dictionaries with enhanced confidence and corrections
        """
        start_time = time.time()

        try:
            # Run OCR
            # easyocr expects a numpy array (BGR format from cv2)
            raw_results = self.reader.readtext(image)

            # Format results with enhancements
            formatted_results = []
            for (bbox, text, confidence) in raw_results:
                # Apply confidence threshold from original detection
                if confidence >= self.confidence_threshold:
                    # Apply text corrections
                    corrected_text = self._apply_text_corrections(text)

                    # Calculate enhanced confidence
                    enhanced_confidence = self._calculate_enhanced_confidence(
                        confidence, text, corrected_text
                    )

                    # Only include if enhanced confidence still meets threshold
                    if enhanced_confidence >= self.confidence_threshold:
                        # Convert bbox numpy types to native Python types
                        converted_bbox = self._convert_numpy(bbox)
                        formatted_results.append({
                            'bbox': converted_bbox,
                            'text': corrected_text,
                            'original_text': text,  # Keep original for debugging
                            'confidence': float(enhanced_confidence),
                            'original_confidence': float(confidence),
                            'text_length': len(corrected_text),
                            'was_corrected': text != corrected_text
                        })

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
                        f"{sum(1 for r in formatted_results if r.get('was_corrected', False))} corrected")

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
        logger.info(f"OCR confidence threshold updated to {self.confidence_threshold}")

    def set_postprocessing_enabled(self, enabled: bool):
        """Enable or disable text post-processing"""
        self.enable_postprocessing = enabled
        logger.info(f"OCR postprocessing {'enabled' if enabled else 'disabled'}")


# Singleton instance for reuse with thread safety
_ocr_service = None
_ocr_service_lock = threading.Lock()


def get_ocr_service(languages: list[str] | None = None,
                   gpu: bool = False,
                   confidence_threshold: float = 0.5,
                   enable_postprocessing: bool = True) -> OCRService:
    """
    Get or create the singleton OCR service instance

    Args:
        languages: List of language codes
        gpu: Whether to use GPU acceleration
        confidence_threshold: Minimum confidence for text detection
        enable_postprocessing: Whether to apply text post-processing for accuracy

    Returns:
        OCRService instance
    """
    global _ocr_service
    if _ocr_service is None:
        with _ocr_service_lock:
            if _ocr_service is None:  # Double-checked locking
                if languages is None:
                    languages = ['en']
                _ocr_service = OCRService(languages, gpu, confidence_threshold, enable_postprocessing)
    return _ocr_service