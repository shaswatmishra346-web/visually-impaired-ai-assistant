"""
Unit tests for OCR service text correction functionality.
"""
from unittest.mock import MagicMock, patch

import numpy as np
import pytest
from app.services.ocr_service import OCRService


class TestOCRServiceTextCorrections:
    """Tests for OCR text correction logic."""

    @pytest.fixture
    def ocr_service(self):
        """Create OCR service with mocked reader."""
        with patch('app.services.ocr_service.easyocr.Reader') as mock_reader_class:
            mock_reader = MagicMock()
            mock_reader_class.return_value = mock_reader
            service = OCRService(languages=['en'], gpu=False)
            service.reader = mock_reader
            return service

    def test_apply_text_corrections_basic(self, ocr_service):
        """Test basic text corrections."""
        # Test common word corrections
        assert ocr_service._apply_text_corrections("teh") == "the"
        assert ocr_service._apply_text_corrections("wth") == "with"
        assert ocr_service._apply_text_corrections("fr") == "for"
        assert ocr_service._apply_text_corrections("pls") == "please"
        assert ocr_service._apply_text_corrections("thx") == "thanks"

    def test_apply_text_corrections_digit_letter(self, ocr_service):
        """Test digit/letter confusion corrections."""
        # Zero/O corrections
        assert ocr_service._apply_text_corrections("0") == "O"
        # Note: "O" followed by digit becomes "0" - but standalone "O" stays "O"

        # One/I corrections
        assert ocr_service._apply_text_corrections("1") == "I"

        # Five/S corrections
        assert ocr_service._apply_text_corrections("5") == "S"

        # Eight/B corrections
        assert ocr_service._apply_text_corrections("8") == "B"

    def test_apply_text_corrections_repeated_chars(self, ocr_service):
        """Test repeated character reduction."""
        # 4+ uppercase repeats reduced to 3
        assert ocr_service._apply_text_corrections("AAAAA") == "AAA"
        assert ocr_service._apply_text_corrections("NNNNN") == "NNN"
        # 5+ lowercase repeats reduced to 2
        assert ocr_service._apply_text_corrections("aaaaa") == "aa"
        # Less than threshold unchanged
        assert ocr_service._apply_text_corrections("AAA") == "AAA"
        assert ocr_service._apply_text_corrections("aaaa") == "aaaa"

    def test_apply_text_corrections_spacing(self, ocr_service):
        """Test spacing normalization."""
        assert ocr_service._apply_text_corrections("hello   world") == "hello world"
        assert ocr_service._apply_text_corrections("  hello  ") == "hello"

    def test_apply_text_corrections_case_insensitive(self, ocr_service):
        """Test corrections are case insensitive."""
        assert ocr_service._apply_text_corrections("TEH") == "THE"
        assert ocr_service._apply_text_corrections("TeH") == "THE"
        assert ocr_service._apply_text_corrections("WTH") == "WITH"

    def test_apply_text_corrections_disabled(self):
        """Test corrections can be disabled."""
        with patch('app.services.ocr_service.easyocr.Reader'):
            service = OCRService(enable_postprocessing=False)
            assert service._apply_text_corrections("teh") == "teh"

    def test_apply_text_corrections_empty(self, ocr_service):
        """Test empty string handling."""
        assert ocr_service._apply_text_corrections("") == ""
        assert ocr_service._apply_text_corrections(None) is None


class TestOCRServiceConfidenceCalculation:
    """Tests for enhanced confidence calculation."""

    @pytest.fixture
    def ocr_service(self):
        """Create OCR service with mocked reader."""
        with patch('app.services.ocr_service.easyocr.Reader'):
            return OCRService(languages=['en'], gpu=False)

    def test_confidence_boost_on_correction(self, ocr_service):
        """Test confidence boost when text is corrected to look more plausible."""
        original = "teh"
        corrected = "the"
        orig_conf = 0.6

        enhanced = ocr_service._calculate_enhanced_confidence(orig_conf, original, corrected)
        assert enhanced > orig_conf
        assert enhanced <= 0.95

    def test_confidence_penalty_empty(self, ocr_service):
        """Test confidence penalty for empty text."""
        enhanced = ocr_service._calculate_enhanced_confidence(0.8, "test", "")
        assert enhanced == 0.4  # 0.8 * 0.5

    def test_confidence_penalty_very_short(self, ocr_service):
        """Test confidence penalty for very short text."""
        enhanced = ocr_service._calculate_enhanced_confidence(0.8, "a", "a")
        assert enhanced == pytest.approx(0.64, rel=0.01)  # 0.8 * 0.8

    def test_confidence_boost_alphanumeric(self, ocr_service):
        """Test confidence boost for alphanumeric text."""
        enhanced = ocr_service._calculate_enhanced_confidence(0.7, "ABC123", "ABC123")
        assert enhanced > 0.7
        assert enhanced <= 0.95

    def test_confidence_penalty_special_chars(self, ocr_service):
        """Test confidence penalty for too many special characters."""
        # More than 30% special chars should reduce confidence
        enhanced = ocr_service._calculate_enhanced_confidence(0.8, "A!@#$%", "A!@#$%")
        assert enhanced < 0.8

    def test_confidence_bounds(self, ocr_service):
        """Test confidence stays within [0, 1]."""
        # Very high confidence with corrections
        enhanced = ocr_service._calculate_enhanced_confidence(0.95, "teh", "the")
        assert enhanced <= 1.0

        # Very low confidence with penalties
        enhanced = ocr_service._calculate_enhanced_confidence(0.1, "!@#", "!@#")
        assert enhanced >= 0.0


class TestOCRServiceNumpyConversion:
    """Tests for numpy type conversion."""

    @pytest.fixture
    def ocr_service(self):
        """Create OCR service with mocked reader."""
        with patch('app.services.ocr_service.easyocr.Reader'):
            return OCRService(languages=['en'], gpu=False)

    def test_convert_numpy_scalar(self, ocr_service):
        """Test conversion of numpy scalar types."""
        assert ocr_service._convert_numpy(np.int32(42)) == 42
        assert ocr_service._convert_numpy(np.float64(3.14)) == 3.14
        assert ocr_service._convert_numpy(np.bool_(True)) is True

    def test_convert_numpy_array(self, ocr_service):
        """Test conversion of numpy arrays."""
        arr = np.array([1, 2, 3])
        result = ocr_service._convert_numpy(arr)
        assert result == [1, 2, 3]

    def test_convert_numpy_nested(self, ocr_service):
        """Test conversion of nested structures with numpy types."""
        data = {
            'bbox': np.array([[10, 20], [30, 40], [50, 60], [70, 80]]),
            'confidence': np.float32(0.95),
            'text': 'hello'
        }
        result = ocr_service._convert_numpy(data)
        assert result['bbox'] == [[10, 20], [30, 40], [50, 60], [70, 80]]
        assert result['confidence'] == 0.95
        assert result['text'] == 'hello'

    def test_convert_numpy_passthrough(self, ocr_service):
        """Test non-numpy types pass through unchanged."""
        assert ocr_service._convert_numpy("string") == "string"
        assert ocr_service._convert_numpy(42) == 42
        assert ocr_service._convert_numpy(3.14) == 3.14
        assert ocr_service._convert_numpy(None) is None
        assert ocr_service._convert_numpy([1, 2, 3]) == [1, 2, 3]