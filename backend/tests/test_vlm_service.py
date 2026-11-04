"""
Unit tests for VLM service.
"""
from unittest.mock import MagicMock, patch

import numpy as np
import pytest
from app.services.vlm_service import VLMService


class TestVLMService:
    """Tests for VLM service."""

    @pytest.fixture
    def vlm_service(self):
        """Create VLM service with mocked model."""
        with patch('app.services.vlm_service.AutoProcessor') as mock_processor_class, \
             patch('app.services.vlm_service.BlipForConditionalGeneration') as mock_model_class, \
             patch('app.services.vlm_service.torch.cuda.is_available', return_value=False):

            mock_processor = MagicMock()
            mock_processor_class.from_pretrained.return_value = mock_processor

            mock_model = MagicMock()
            mock_model_class.from_pretrained.return_value = mock_model

            service = VLMService(model_name="test-model", max_new_tokens=50)
            service._processor = mock_processor
            service._model = mock_model
            service._model_loaded = True
            service._device = "cpu"

            return service

    def test_init_sets_properties(self):
        """Test initialization sets properties."""
        with patch('app.services.vlm_service.torch.cuda.is_available', return_value=False):
            service = VLMService(model_name="custom-model", max_new_tokens=100)
            assert service.model_name == "custom-model"
            assert service.max_new_tokens == 100
            assert service._device == "cpu"

    def test_init_detects_cuda(self):
        """Test CUDA detection."""
        with patch('app.services.vlm_service.torch.cuda.is_available', return_value=True):
            service = VLMService()
            assert service._device == "cuda"

    def test_preprocess_image(self, vlm_service):
        """Test image preprocessing."""
        # Create a test image (BGR format)
        img = np.zeros((480, 640, 3), dtype=np.uint8)
        img[:] = (255, 0, 0)  # Blue in BGR

        pil_image = vlm_service._preprocess_image(img)

        # Should return a PIL Image
        from PIL import Image
        assert isinstance(pil_image, Image.Image)
        assert pil_image.size == (640, 480)

    def test_describe_scene_returns_description(self, vlm_service):
        """Test scene description generation."""
        # Mock the processor decode to return a description
        vlm_service._processor.decode.return_value = "A person sitting at a desk"

        img = np.zeros((480, 640, 3), dtype=np.uint8)
        description = vlm_service.describe_scene(img)

        assert description == "A person sitting at a desk"
        vlm_service._processor.assert_called()
        vlm_service._model.generate.assert_called()

    def test_describe_scene_handles_empty_description(self, vlm_service):
        """Test fallback for empty description."""
        vlm_service._processor.decode.return_value = ""

        img = np.zeros((480, 640, 3), dtype=np.uint8)
        description = vlm_service.describe_scene(img)

        assert "Scene contains various objects" in description

    def test_describe_scene_handles_short_description(self, vlm_service):
        """Test fallback for very short description."""
        vlm_service._processor.decode.return_value = "Hi"

        img = np.zeros((480, 640, 3), dtype=np.uint8)
        description = vlm_service.describe_scene(img)

        assert "Scene contains various objects" in description

    def test_describe_scene_handles_error(self, vlm_service):
        """Test error handling returns fallback description."""
        vlm_service._processor.side_effect = Exception("Model error")

        img = np.zeros((480, 640, 3), dtype=np.uint8)
        description = vlm_service.describe_scene(img)

        assert "temporarily unavailable" in description

    def test_warm_up_calls_describe_scene(self, vlm_service):
        """Test warm_up calls describe_scene with dummy image."""
        vlm_service.describe_scene = MagicMock(return_value="warmup")

        vlm_service.warm_up()

        vlm_service.describe_scene.assert_called_once()
        # Check it was called with a dummy image (zeros array)
        call_args = vlm_service.describe_scene.call_args[0][0]
        assert isinstance(call_args, np.ndarray)
        assert call_args.shape == (480, 640, 3)

    def test_get_performance_stats_empty(self):
        """Test performance stats when no requests made."""
        with patch('app.services.vlm_service.torch.cuda.is_available', return_value=False):
            service = VLMService()
            stats = service.get_performance_stats()

            assert stats['avg_processing_time_ms'] == 0
            assert stats['descriptions_generated'] == 0
            assert stats['last_description'] == ""

    def test_get_performance_stats_with_data(self, vlm_service):
        """Test performance stats with recorded data."""
        vlm_service.processing_times = [1.0, 1.5, 2.0]
        vlm_service.description_count = 3
        vlm_service.last_description = "Test description"

        stats = vlm_service.get_performance_stats()

        assert stats['avg_processing_time_ms'] == pytest.approx(1500, rel=0.1)  # avg of 1.0, 1.5, 2.0 in ms
        assert stats['descriptions_generated'] == 3
        assert stats['last_description'] == "Test description"

    def test_lazy_model_loading(self):
        """Test model loads on first use."""
        with patch('app.services.vlm_service.AutoProcessor') as mock_processor_class, \
             patch('app.services.vlm_service.BlipForConditionalGeneration') as mock_model_class, \
             patch('app.services.vlm_service.torch.cuda.is_available', return_value=False):

            mock_processor = MagicMock()
            mock_processor_class.from_pretrained.return_value = mock_processor
            mock_model = MagicMock()
            mock_model_class.from_pretrained.return_value = mock_model

            service = VLMService()
            assert service._model_loaded is False

            # Trigger lazy loading
            service._initialize_model()

            assert service._model_loaded is True
            mock_processor_class.from_pretrained.assert_called_once()
            mock_model_class.from_pretrained.assert_called_once()

    def test_max_new_tokens_used_in_generation(self, vlm_service):
        """Test max_new_tokens is passed to model generate."""
        vlm_service._processor.decode.return_value = "Description"

        img = np.zeros((480, 640, 3), dtype=np.uint8)
        vlm_service.describe_scene(img)

        # Check generate was called with max_new_tokens
        generate_call = vlm_service._model.generate.call_args
        assert generate_call.kwargs.get('max_new_tokens') == 50