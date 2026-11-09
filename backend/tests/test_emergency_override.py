"""
Unit tests for Emergency Override functionality.
"""
import pytest
import time
from unittest.mock import Mock, patch
import numpy as np

from app.api.websocket import (
    check_emergency_conditions,
    run_local_emergency_check,
    EmergencyState,
    EMERGENCY_DISTANCE_THRESHOLD,
    EMERGENCY_CLASSES,
    EMERGENCY_DEBOUNCE_SECONDS,
    EMERGENCY_APPROACH_RATE
)


class TestEmergencyConditions:
    """Tests for emergency condition detection."""

    @pytest.fixture
    def emergency_state(self):
        """Create fresh emergency state for each test."""
        return EmergencyState()

    @pytest.fixture
    def sample_detections(self):
        """Sample detections for testing."""
        return [
            {"label": "person", "distance": 0.8, "direction": "left"},
            {"label": "car", "distance": 5.0, "direction": "center"},
            {"label": "chair", "distance": 2.0, "direction": "right"}
        ]

    def test_proximity_alert_person_close(self, emergency_state, sample_detections):
        """Test emergency alert for person within threshold."""
        alerts = check_emergency_conditions(sample_detections, emergency_state, 640, 480)

        person_alerts = [a for a in alerts if a["label"] == "person"]
        assert len(person_alerts) == 1
        assert person_alerts[0]["type"] == "proximity"
        assert person_alerts[0]["distance"] == 0.8
        assert "Warning:" in person_alerts[0]["message"]

    def test_no_alert_for_far_objects(self, emergency_state):
        """Test no alert for objects beyond threshold."""
        detections = [
            {"label": "person", "distance": 2.0, "direction": "left"},  # Beyond 1.0m threshold
            {"label": "car", "distance": 10.0, "direction": "center"}
        ]

        alerts = check_emergency_conditions(detections, emergency_state, 640, 480)
        assert len(alerts) == 0

    def test_alert_for_emergency_classes(self, emergency_state):
        """Test alerts for all emergency classes within threshold."""
        for cls in EMERGENCY_CLASSES:
            detections = [{"label": cls, "distance": 0.5, "direction": "center"}]
            alerts = check_emergency_conditions(detections, emergency_state, 640, 480)
            assert len(alerts) == 1, f"Should alert for {cls}"
            assert alerts[0]["label"] == cls

    def test_no_alert_for_non_emergency_classes(self, emergency_state):
        """Test no alert for non-emergency classes even when close."""
        detections = [
            {"label": "book", "distance": 0.3, "direction": "center"},  # Not in emergency classes
            {"label": "cup", "distance": 0.2, "direction": "left"}
        ]

        alerts = check_emergency_conditions(detections, emergency_state, 640, 480)
        assert len(alerts) == 0

    def test_debounce_prevents_duplicate_alerts(self, emergency_state):
        """Test debounce prevents repeated alerts for same object."""
        detections = [{"label": "person", "distance": 0.8, "direction": "left"}]

        # First alert
        alerts1 = check_emergency_conditions(detections, emergency_state, 640, 480)
        assert len(alerts1) == 1

        # Immediate second check - should be debounced
        alerts2 = check_emergency_conditions(detections, emergency_state, 640, 480)
        assert len(alerts2) == 0

    def test_debounce_allows_after_timeout(self, emergency_state):
        """Test debounce allows alert after timeout."""
        detections = [{"label": "person", "distance": 0.8, "direction": "left"}]

        # First alert
        alerts1 = check_emergency_conditions(detections, emergency_state, 640, 480)
        assert len(alerts1) == 1

        # Manually advance time past debounce
        emergency_state.last_alert_time = time.time() - EMERGENCY_DEBOUNCE_SECONDS - 1

        alerts2 = check_emergency_conditions(detections, emergency_state, 640, 480)
        assert len(alerts2) == 1

    def test_approaching_alert(self, emergency_state):
        """Test alert for rapidly approaching object."""
        detections = [{"label": "car", "distance": 2.0, "direction": "center"}]

        # First frame - establish baseline
        alerts1 = check_emergency_conditions(detections, emergency_state, 640, 480)
        assert len(alerts1) == 0

        # Second frame - car approaching rapidly (> 0.5m/frame)
        detections[0]["distance"] = 1.3  # Approached 0.7m
        alerts2 = check_emergency_conditions(detections, emergency_state, 640, 480)

        approach_alerts = [a for a in alerts2 if a["type"] == "approaching"]
        assert len(approach_alerts) == 1
        assert approach_alerts[0]["approach_rate"] == 0.7

    def test_no_approaching_alert_when_slow(self, emergency_state):
        """Test no approaching alert for slow movement."""
        detections = [{"label": "car", "distance": 2.0, "direction": "center"}]

        check_emergency_conditions(detections, emergency_state, 640, 480)

        # Slow approach (< 0.5m/frame)
        detections[0]["distance"] = 1.8
        alerts = check_emergency_conditions(detections, emergency_state, 640, 480)

        approach_alerts = [a for a in alerts if a["type"] == "approaching"]
        assert len(approach_alerts) == 0

    def test_approaching_only_within_range(self, emergency_state):
        """Test approaching alert only triggers within 3m."""
        detections = [{"label": "car", "distance": 5.0, "direction": "center"}]

        check_emergency_conditions(detections, emergency_state, 640, 480)

        # Rapid approach but far away (> 3m)
        detections[0]["distance"] = 3.5
        alerts = check_emergency_conditions(detections, emergency_state, 640, 480)

        approach_alerts = [a for a in alerts if a["type"] == "approaching"]
        assert len(approach_alerts) == 0

    def test_distance_tracking_cleanup(self, emergency_state):
        """Test old distance entries are cleaned up."""
        # Add some detections
        detections1 = [
            {"label": "person", "distance": 2.0, "direction": "left"},
            {"label": "car", "distance": 5.0, "direction": "center"}
        ]
        check_emergency_conditions(detections1, emergency_state, 640, 480)

        # New frame with only person
        detections2 = [{"label": "person", "distance": 1.5, "direction": "left"}]
        check_emergency_conditions(detections2, emergency_state, 640, 480)

        # Car should be removed from tracking
        assert "car" not in emergency_state.last_distances
        assert "person" in emergency_state.last_distances

    def test_run_local_emergency_check(self, emergency_state):
        """Test local emergency check function."""
        img = np.zeros((480, 640, 3), dtype=np.uint8)
        detections = [{"label": "person", "distance": 0.5, "direction": "center"}]

        alerts = run_local_emergency_check(img, detections, emergency_state)

        assert len(alerts) == 1
        assert alerts[0]["type"] == "proximity"
        assert alerts[0]["label"] == "person"

    def test_emergency_constants(self):
        """Test emergency constants have expected values."""
        assert EMERGENCY_DISTANCE_THRESHOLD == 1.0
        assert EMERGENCY_DEBOUNCE_SECONDS == 3.0
        assert EMERGENCY_APPROACH_RATE == 0.5
        assert "person" in EMERGENCY_CLASSES
        assert "car" in EMERGENCY_CLASSES
        assert "stop sign" in EMERGENCY_CLASSES
        assert "traffic light" in EMERGENCY_CLASSES

    def test_multiple_emergency_objects(self, emergency_state):
        """Test multiple emergency objects in one frame."""
        detections = [
            {"label": "person", "distance": 0.5, "direction": "left"},
            {"label": "car", "distance": 0.8, "direction": "right"},
            {"label": "stop sign", "distance": 0.9, "direction": "center"}
        ]

        alerts = check_emergency_conditions(detections, emergency_state, 640, 480)

        assert len(alerts) == 3
        labels = {a["label"] for a in alerts}
        assert labels == {"person", "car", "stop sign"}

    def test_case_insensitive_label_matching(self, emergency_state):
        """Test label matching is case-insensitive."""
        detections = [
            {"label": "PERSON", "distance": 0.5, "direction": "left"},
            {"label": "Car", "distance": 0.5, "direction": "right"},
            {"label": "Stop Sign", "distance": 0.5, "direction": "center"}
        ]

        alerts = check_emergency_conditions(detections, emergency_state, 640, 480)
        assert len(alerts) == 3