import os
import pytest
from unittest.mock import patch, MagicMock
from app.services.transcription_service import transcribe_audio, _get_model
import app.services.transcription_service as ts

@pytest.fixture(autouse=True)
def reset_model_cache():
    """Reset the global model cache before each test."""
    ts._whisper_model = None
    yield
    ts._whisper_model = None

@patch("app.services.transcription_service.settings")
def test_transcription_disabled(mock_settings):
    mock_settings.transcription_enabled = False
    transcript, error = transcribe_audio("dummy.mp4")
    assert transcript is None
    assert "Transcription unavailable: Transcription service not configured" in error

@patch("app.services.transcription_service.settings")
def test_whisper_import_unavailable(mock_settings, monkeypatch):
    mock_settings.transcription_enabled = True
    import sys
    
    # Temporarily remove whisper from sys.modules to simulate missing dependency
    with patch.dict(sys.modules, {"whisper": None}):
        transcript, error = transcribe_audio("dummy.mp4")
        assert transcript is None
        assert "Transcription unavailable: Transcription service not fully implemented" in error

@patch("app.services.transcription_service.settings")
@patch("app.services.transcription_service._get_model")
def test_successful_transcription(mock_get_model, mock_settings):
    mock_settings.transcription_enabled = True
    import sys
    mock_model = MagicMock()
    mock_model.transcribe.return_value = {"text": "  This is a valid transcript.  "}
    mock_get_model.return_value = mock_model
    
    mock_torch = MagicMock()
    mock_torch.cuda.is_available.return_value = False
    mock_whisper = MagicMock()
    
    with patch.dict(sys.modules, {"torch": mock_torch, "whisper": mock_whisper}):
        transcript, error = transcribe_audio("dummy.mp4")
        assert error is None
        assert transcript == "This is a valid transcript."
        mock_model.transcribe.assert_called_once_with(
            "dummy.mp4",
            language="en",
            fp16=False
        )

@patch("app.services.transcription_service.settings")
@patch("app.services.transcription_service._get_model")
def test_empty_transcript(mock_get_model, mock_settings):
    mock_settings.transcription_enabled = True
    import sys
    mock_model = MagicMock()
    mock_model.transcribe.return_value = {"text": "   "}
    mock_get_model.return_value = mock_model
    
    mock_torch = MagicMock()
    mock_whisper = MagicMock()
    
    with patch.dict(sys.modules, {"torch": mock_torch, "whisper": mock_whisper}):
        transcript, error = transcribe_audio("dummy.mp4")
        assert transcript is None
        assert "Transcription produced no speech/text" in error

@patch("app.services.transcription_service.settings")
@patch("app.services.transcription_service._get_model")
def test_transcription_exception(mock_get_model, mock_settings):
    mock_settings.transcription_enabled = True
    import sys
    mock_model = MagicMock()
    mock_model.transcribe.side_effect = RuntimeError("CUDA error")
    mock_get_model.return_value = mock_model
    
    mock_torch = MagicMock()
    mock_whisper = MagicMock()
    
    with patch.dict(sys.modules, {"torch": mock_torch, "whisper": mock_whisper}):
        transcript, error = transcribe_audio("dummy.mp4")
        assert transcript is None
        assert "Transcription failed due to an internal error" in error
