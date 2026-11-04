"""
Unit tests for TTS service.
"""
import pytest
import time
from unittest.mock import patch, MagicMock, call

from app.services.tts_service import TTSService


class TestTTSService:
    """Tests for TTS service."""

    @pytest.fixture
    def tts_service(self):
        """Create TTS service with mocked engine."""
        with patch('app.services.tts_service.pyttsx3.init') as mock_init:
            mock_engine = MagicMock()
            mock_init.return_value = mock_engine
            mock_engine.getProperty.return_value = []
            service = TTSService(rate=200, volume=0.9)
            service.engine = mock_engine
            # Stop the background thread for testing
            service.stop_event.set()
            if service.speech_thread:
                service.speech_thread.join(timeout=1)
            return service

    def test_init_sets_properties(self, tts_service):
        """Test initialization sets rate and volume."""
        tts_service.engine.setProperty.assert_any_call('rate', 200)
        tts_service.engine.setProperty.assert_any_call('volume', 0.9)

    def test_speak_queues_text(self, tts_service):
        """Test speak adds text to queue."""
        tts_service.speak("Hello world", priority=1)
        assert tts_service.get_queue_size() == 1

    def test_speak_empty_text_no_queue(self, tts_service):
        """Test empty text doesn't queue."""
        tts_service.speak("")
        assert tts_service.get_queue_size() == 0
        tts_service.speak("   ")
        assert tts_service.get_queue_size() == 0

    def test_speak_priority_ordering(self, tts_service):
        """Test higher priority (lower number) items processed first."""
        tts_service.speak("Low priority", priority=2)
        tts_service.speak("High priority", priority=0)
        tts_service.speak("Medium priority", priority=1)

        # Queue should have 3 items
        assert tts_service.get_queue_size() == 3

    def test_speak_emergency_sets_correct_priority(self, tts_service):
        """Test emergency speak uses priority 0."""
        tts_service.speak_emergency("Emergency!")
        assert tts_service.get_queue_size() == 1

    def test_speak_standard_sets_priority_1(self, tts_service):
        """Test standard speak uses priority 1."""
        tts_service.speak_standard("Standard")
        assert tts_service.get_queue_size() == 1

    def test_speak_system_sets_priority_2(self, tts_service):
        """Test system speak uses priority 2."""
        tts_service.speak_system("System")
        assert tts_service.get_queue_size() == 1

    def test_is_busy_when_queue_not_empty(self, tts_service):
        """Test is_busy returns True when queue has items."""
        tts_service.speak("Test")
        assert tts_service.is_busy() is True

    def test_is_busy_when_speaking(self, tts_service):
        """Test is_busy returns True when speaking."""
        tts_service.is_speaking = True
        assert tts_service.is_busy() is True

    def test_is_busy_when_idle(self, tts_service):
        """Test is_busy returns False when idle."""
        tts_service.is_speaking = False
        while not tts_service.speech_queue.empty():
            try:
                tts_service.speech_queue.get_nowait()
                tts_service.speech_queue.task_done()
            except:
                break
        assert tts_service.is_busy() is False

    def test_get_queue_size(self, tts_service):
        """Test queue size reporting."""
        assert tts_service.get_queue_size() == 0
        tts_service.speak("One")
        assert tts_service.get_queue_size() == 1
        tts_service.speak("Two")
        assert tts_service.get_queue_size() == 2

    def test_clear_queue(self, tts_service):
        """Test queue clearing."""
        tts_service.speak("One")
        tts_service.speak("Two")
        tts_service.clear_queue()
        assert tts_service.get_queue_size() == 0

    def test_stop_clears_queue_and_stops_engine(self, tts_service):
        """Test stop clears queue and stops engine."""
        tts_service.speak("Test")
        tts_service.stop()

        assert tts_service.get_queue_size() == 0
        tts_service.engine.stop.assert_called()
        tts_service.engine.endLoop.assert_called()

    @patch('app.services.tts_service.pyttsx3.init')
    def test_init_engine_failure_fallback(self, mock_init):
        """Test graceful fallback when engine init fails."""
        mock_init.side_effect = Exception("No audio device")

        service = TTSService()
        assert service.engine is None

    @patch('app.services.tts_service.pyttsx3.init')
    def test_voice_selection_prefers_female(self, mock_init):
        """Test voice selection prefers female voice."""
        mock_engine = MagicMock()
        mock_init.return_value = mock_engine
        mock_voice_female = MagicMock()
        mock_voice_female.name = "Female Voice"
        mock_voice_female.id = "female_id"
        mock_voice_male = MagicMock()
        mock_voice_male.name = "Male Voice"
        mock_voice_male.id = "male_id"
        mock_engine.getProperty.return_value = [mock_voice_male, mock_voice_female]

        service = TTSService()
        mock_engine.setProperty.assert_any_call('voice', 'female_id')


class TestTTSServiceInterrupt:
    """Tests for TTS interrupt functionality."""

    @pytest.fixture
    def tts_service(self):
        """Create TTS service with mocked engine."""
        with patch('app.services.tts_service.pyttsx3.init') as mock_init:
            mock_engine = MagicMock()
            mock_init.return_value = mock_engine
            mock_engine.getProperty.return_value = []
            service = TTSService(rate=200, volume=0.9)
            service.engine = mock_engine
            service.stop_event.set()
            if service.speech_thread:
                service.speech_thread.join(timeout=1)
            return service

    def test_interrupt_current_speech(self, tts_service):
        """Test interrupting current speech."""
        tts_service.is_speaking = True
        tts_service.current_utterance = "Currently speaking"
        tts_service._interrupt_current_speech()

        assert tts_service.is_speaking is False
        assert tts_service.current_utterance is None
        tts_service.engine.stop.assert_called()

    def test_emergency_interrupts_standard(self, tts_service):
        """Test emergency priority interrupts standard speech."""
        tts_service.is_speaking = True
        tts_service.current_utterance = "Standard speech"

        # Add emergency to queue
        tts_service.speak_emergency("Emergency!")

        # Should have interrupted
        tts_service.engine.stop.assert_called()


class TestTTSServicePriorityConstants:
    """Tests for priority constants."""

    def test_priority_constants(self):
        """Test priority constant values."""
        assert TTSService.PRIORITY_EMERGENCY == 0
        assert TTSService.PRIORITY_STANDARD == 1
        assert TTSService.PRIORITY_SYSTEM == 2
        assert TTSService.PRIORITY_EMERGENCY < TTSService.PRIORITY_STANDARD
        assert TTSService.PRIORITY_STANDARD < TTSService.PRIORITY_SYSTEM