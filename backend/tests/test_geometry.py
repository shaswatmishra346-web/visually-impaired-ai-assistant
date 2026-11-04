"""
Unit tests for geometry utilities.
"""
import pytest
from app.core.geometry import (
    AVG_HEIGHTS,
    DEFAULT_FOCAL_FACTOR,
    MIN_DISTANCE,
    estimate_distance,
    format_detection,
    get_direction,
)


class TestEstimateDistance:
    """Tests for estimate_distance function."""

    def test_estimate_distance_known_object(self):
        """Test distance estimation for a known object (person)."""
        # Person avg height 1.7m, image height 480px, bbox height 240px
        # distance = (1.7 * 480) / 240 * 0.5 = 1.7m
        distance = estimate_distance(bbox_height=240, image_height=480, label="person")
        assert distance == pytest.approx(1.7, rel=0.1)

    def test_estimate_distance_unknown_object(self):
        """Test distance estimation for unknown object (uses default 1.0m)."""
        distance = estimate_distance(bbox_height=100, image_height=480, label="unknown_object")
        expected = (1.0 * 480) / 100 * 0.5
        assert distance == pytest.approx(expected, rel=0.1)

    def test_estimate_distance_zero_height(self):
        """Test distance estimation with zero bbox height returns 0."""
        distance = estimate_distance(bbox_height=0, image_height=480, label="person")
        assert distance == 0.0

    def test_estimate_distance_negative_height(self):
        """Test distance estimation with negative bbox height returns 0."""
        distance = estimate_distance(bbox_height=-10, image_height=480, label="person")
        assert distance == 0.0

    def test_estimate_distance_min_distance(self):
        """Test that distance is never less than MIN_DISTANCE."""
        # Very large bbox should give very small distance, but clamped to MIN_DISTANCE
        distance = estimate_distance(bbox_height=10000, image_height=480, label="person")
        assert distance >= MIN_DISTANCE

    def test_estimate_distance_custom_focal_factor(self):
        """Test distance estimation with custom focal factor."""
        distance = estimate_distance(
            bbox_height=240,
            image_height=480,
            label="person",
            focal_factor=1.0
        )
        expected = (1.7 * 480) / 240 * 1.0
        assert distance == pytest.approx(expected, rel=0.1)


class TestGetDirection:
    """Tests for get_direction function."""

    def test_get_direction_left(self):
        """Test direction detection for left side."""
        assert get_direction(box_center_x=100, image_width=640) == "left"
        assert get_direction(box_center_x=200, image_width=640) == "left"

    def test_get_direction_center(self):
        """Test direction detection for center."""
        assert get_direction(box_center_x=300, image_width=640) == "center"
        assert get_direction(box_center_x=350, image_width=640) == "center"

    def test_get_direction_right(self):
        """Test direction detection for right side."""
        assert get_direction(box_center_x=450, image_width=640) == "right"
        assert get_direction(box_center_x=600, image_width=640) == "right"

    def test_get_direction_boundary_left_center(self):
        """Test boundary between left and center (33%)."""
        boundary = 640 * 0.33
        assert get_direction(boundary - 1, 640) == "left"
        assert get_direction(boundary + 1, 640) == "center"

    def test_get_direction_boundary_center_right(self):
        """Test boundary between center and right (66%)."""
        boundary = 640 * 0.66
        assert get_direction(boundary - 1, 640) == "center"
        assert get_direction(boundary + 1, 640) == "right"


class TestFormatDetection:
    """Tests for format_detection function."""

    def test_format_detection_basic(self):
        """Test basic detection formatting."""
        det = {
            'bbox': [100, 100, 200, 200],
            'confidence': 0.9,
            'class_name': 'person'
        }
        result = format_detection(det, image_width=640, image_height=480)

        assert result['bbox'] == [100.0, 100.0, 200.0, 200.0]
        assert result['label'] == 'person'
        assert result['confidence'] == 0.9
        assert result['distance'] > 0
        assert result['direction'] in ['left', 'center', 'right']

    def test_format_detection_left_side(self):
        """Test detection on left side of image."""
        det = {
            'bbox': [50, 100, 100, 200],
            'confidence': 0.8,
            'class_name': 'car'
        }
        result = format_detection(det, image_width=640, image_height=480)
        assert result['direction'] == 'left'

    def test_format_detection_right_side(self):
        """Test detection on right side of image."""
        det = {
            'bbox': [500, 100, 550, 200],
            'confidence': 0.8,
            'class_name': 'car'
        }
        result = format_detection(det, image_width=640, image_height=480)
        assert result['direction'] == 'right'

    def test_format_detection_center(self):
        """Test detection in center of image."""
        det = {
            'bbox': [300, 100, 350, 200],
            'confidence': 0.8,
            'class_name': 'car'
        }
        result = format_detection(det, image_width=640, image_height=480)
        assert result['direction'] == 'center'

    def test_format_detection_custom_focal_factor(self):
        """Test detection formatting with custom focal factor."""
        det = {
            'bbox': [100, 100, 200, 200],
            'confidence': 0.9,
            'class_name': 'person'
        }
        result = format_detection(det, image_width=640, image_height=480, focal_factor=1.0)
        # Distance should be doubled with focal_factor=1.0 vs 0.5
        result_default = format_detection(det, image_width=640, image_height=480, focal_factor=0.5)
        assert result['distance'] == pytest.approx(result_default['distance'] * 2, rel=0.1)


class TestConstants:
    """Tests for geometry constants."""

    def test_avg_heights_completeness(self):
        """Test that AVG_HEIGHTS contains expected COCO classes."""
        expected_classes = ['person', 'car', 'bicycle', 'dog', 'cat', 'chair', 'laptop', 'cell phone']
        for cls in expected_classes:
            assert cls in AVG_HEIGHTS
            assert AVG_HEIGHTS[cls] > 0

    def test_default_focal_factor(self):
        """Test DEFAULT_FOCAL_FACTOR is positive."""
        assert DEFAULT_FOCAL_FACTOR > 0

    def test_min_distance(self):
        """Test MIN_DISTANCE is positive."""
        assert MIN_DISTANCE > 0