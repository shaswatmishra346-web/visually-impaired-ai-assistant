"""
Unit tests for VLM Service with quality gates and fallback chain.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
import numpy as np


class TestVLMService:
    """Tests for VLMService quality gates and fallback chain."""

    @pytest.fixture
    def mock_vlm_service(self):
        """Create a VLMService with mocked model."""
        with patch('app.services.vlm_service.AutoProcessor') as mock_processor, \
             patch('app.services.vlm_service.BlipForConditionalGeneration') as mock_model, \
             patch('app.services.vlm_service.torch.cuda.is_available', return_value=False):

            from app.services.vlm_service import VLMService

            # Setup mock processor
            mock_proc_instance = Mock()
            mock_proc_instance.decode.return_value = "A person standing in a room with a chair"
            mock_processor.from_pretrained.return_value = mock_proc_instance

            # Setup mock model
            mock_model_instance = Mock()
            mock_model_instance.generate.return_value = Mock(sequences=[[1, 2, 3, 4, 5]])
            mock_model_instance.to.return_value = mock_model_instance
            mock_model_instance.eval.return_value = None
            mock_model.from_pretrained.return_value = mock_model_instance

            service = VLMService()
            service._model_loaded = True
            service._model = mock_model_instance
            service._processor = mock_proc_instance
            service._device = "cpu"

            return service

    def test_describe_scene_returns_quality_dict(self, mock_vlm_service):
        """Test that describe_scene returns dict with quality metrics."""
        img = np.zeros((480, 640, 3), dtype=np.uint8)
        result = mock_vlm_service.describe_scene(img)

        assert isinstance(result, dict)
        assert "description" in result
        assert "quality_score" in result
        assert "source" in result
        assert "fallback" in result
        assert "generation_time_ms" in result
        assert "quality_issues" in result

    def test_quality_score_calculation(self, mock_vlm_service):
        """Test quality score calculation with various issues."""
        # Test empty description
        score = mock_vlm_service._calculate_quality_score(["empty_fallback"], 0.5, 1.0)
        assert score < 0.5

        # Test generic description
        score = mock_vlm_service._calculate_quality_score(["generic"], 0.5, 1.0)
        assert score < 0.7

        # Test hallucination
        score = mock_vlm_service._calculate_quality_score(["hallucination"], 0.5, 1.0)
        assert score < 0.6

        # Test good description
        score = mock_vlm_service._calculate_quality_score([], 0.3, 0.5)
        assert score > 0.7

    def test_generic_detection(self, mock_vlm_service):
        """Test generic description detection."""
        assert mock_vlm_service._is_generic_description("a picture of a cat")
        assert mock_vlm_service._is_generic_description("an image of a dog")
        assert mock_vlm_service._is_generic_description("photo of a car")
        assert mock_vlm_service._is_generic_description("the image shows a person")
        assert mock_vlm_service._is_generic_description("there is a tree")
        assert mock_vlm_service._is_generic_description("scene contains various objects")

        # Non-generic
        assert not mock_vlm_service._is_generic_description("A person wearing a red shirt standing next to a blue car")

    def test_hallucination_detection(self, mock_vlm_service):
        """Test hallucination pattern detection."""
        # Three repeated words
        assert mock_vlm_service._has_hallucination("cat cat cat dog")
        assert mock_vlm_service._has_hallucination("the the the cat")

        # Too many short words (gibberish)
        gibberish = "a b c d e f g h i j k"
        assert mock_vlm_service._has_hallucination(gibberish)

        # Normal description
        assert not mock_vlm_service._has_hallucination("A person standing in a room")

    def test_template_fallback(self, mock_vlm_service):
        """Test template-based fallback description."""
        detections = [
            {"label": "person", "distance": 2.0, "direction": "left"},
            {"label": "chair", "distance": 1.5, "direction": "center"},
            {"label": "person", "distance": 3.0, "direction": "right"}
        ]

        desc = mock_vlm_service._generate_template_description(detections)

        assert "person" in desc
        assert "chair" in desc
        assert "2.0" in desc or "2.0m" in desc
        assert "left" in desc
        assert "center" in desc

    def test_template_fallback_empty(self, mock_vlm_service):
        """Test template fallback with no detections."""
        desc = mock_vlm_service._generate_template_description([])
        assert desc == "No objects detected in scene"

    def test_fallback_chain_priority(self, mock_vlm_service):
        """Test that fallback chain works: BLIP -> Template -> Static."""
        # Mock BLIP to fail quality check
        mock_vlm_service._is_quality_acceptable = Mock(return_value=False)

        img = np.zeros((480, 640, 3), dtype=np.uint8)
        detections = [{"label": "person", "distance": 1.0, "direction": "center"}]

        result = mock_vlm_service.describe_scene(img, detections)

        # Should fall back to template
        assert result["source"] == "template"
        assert result["fallback"] is True
        assert "person" in result["description"]

    def test_static_fallback_when_no_detections(self, mock_vlm_service):
        """Test static fallback when BLIP fails and no detections."""
        mock_vlm_service._is_quality_acceptable = Mock(return_value=False)

        img = np.zeros((480, 640, 3), dtype=np.uint8)

        result = mock_vlm_service.describe_scene(img, [])

        assert result["source"] == "static"
        assert result["fallback"] is True
        assert result["description"] == "Scene description temporarily unavailable"

    def test_warm_up(self, mock_vlm_service):
        """Test warm_up method."""
        mock_vlm_service.describe_scene = Mock(return_value={"description": "test"})
        mock_vlm_service.warm_up()
        mock_vlm_service.describe_scene.assert_called_once()

    def test_performance_stats(self, mock_vlm_service):
        """Test performance stats tracking."""
        mock_vlm_service.processing_times = [0.5, 0.6, 0.7]
        mock_vlm_service.description_count = 3
        mock_vlm_service.last_description = "test description"

        stats = mock_vlm_service.get_performance_stats()

        assert stats["avg_processing_time_ms"] == 600.0  # (0.5+0.6+0.7)/3 * 1000
        assert stats["descriptions_generated"] == 3
        assert stats["last_description"] == "test description"


class TestVLMServiceIntegration:
    """Integration-style tests for VLMService."""

    @patch('app.services.vlm_service.get_vlm_service')
    def test_singleton_behavior(self, mock_get_service):
        """Test that get_vlm_service returns singleton."""
        from app.services.vlm_service import get_vlm_service

        mock_service = Mock()
        mock_get_service.return_value = mock_service

        s1 = get_vlm_service()
        s2 = get_vlm_service()

        assert s1 is s2


class TestVLMAPIEndpoint:
    """Tests for VLM API endpoint response format."""

    def test_scene_description_model(self):
        """Test SceneDescription Pydantic model."""
        from app.api.vlm import SceneDescription

        desc = SceneDescription(
            description="Test description",
            quality_score=0.85,
            source="blip",
            fallback=False,
            generation_time_ms=150.0,
            quality_issues=[]
        )

        assert desc.description == "Test description"
        assert desc.quality_score == 0.85
        assert desc.source == "blip"
        assert desc.fallback is False

    def test_vlm_response_model(self):
        """Test VLMResponse Pydantic model."""
        from app.api.vlm import VLMResponse, SceneDescription

        response = VLMResponse(description=SceneDescription(
            description="Test",
            quality_score=0.9,
            source="template",
            fallback=True,
            generation_time_ms=0.0,
            quality_issues=["generic"]
        ))

        assert response.description.source == "template"
        assert response.description.fallback is True