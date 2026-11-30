import os
import logging
import traceback
from app.core.config import settings

logger = logging.getLogger(__name__)

_whisper_model = None

# FFmpeg is required by Whisper for audio decoding.
# On Windows, FFmpeg may not be on the system PATH when the process is launched
# by uvicorn. We explicitly inject the known FFmpeg bin directory here so that
# the subprocess.run(['ffmpeg', ...]) call inside whisper/audio.py succeeds.
_FFMPEG_DIRS = [
    settings.ffmpeg_dir,  # Configurable via .env
    r"C:\ffmpeg\ffmpeg-9.0.2-essentials_build\bin",  # Known install location
    r"C:\ffmpeg\bin",
    r"C:\Program Files\ffmpeg\bin",
]

def _ensure_ffmpeg_on_path() -> None:
    """Prepend the FFmpeg bin directory to os.environ['PATH'] if not already present."""
    current_path = os.environ.get("PATH", "")
    for ffmpeg_dir in _FFMPEG_DIRS:
        if not ffmpeg_dir:
            continue
        # Normalise for comparison
        ffmpeg_dir_norm = os.path.normcase(os.path.abspath(ffmpeg_dir))
        existing_dirs = [os.path.normcase(os.path.abspath(d)) for d in current_path.split(os.pathsep) if d]
        if ffmpeg_dir_norm not in existing_dirs and os.path.isdir(ffmpeg_dir):
            logger.info(f"Adding FFmpeg directory to PATH: {ffmpeg_dir}")
            os.environ["PATH"] = ffmpeg_dir + os.pathsep + current_path
            break


def _get_model():
    global _whisper_model
    if _whisper_model is not None:
        return _whisper_model

    _ensure_ffmpeg_on_path()

    try:
        import whisper
        import torch
    except ImportError:
        return None

    model_name = settings.transcription_model
    device = "cuda" if torch.cuda.is_available() else "cpu"

    try:
        # Load the model and cache it in memory
        _whisper_model = whisper.load_model(model_name, device=device)
        logger.info(f"Whisper model '{model_name}' loaded on {device}")
        return _whisper_model
    except Exception as e:
        logger.error(f"Failed to load Whisper model '{model_name}': {e}")
        return None


def transcribe_audio(audio_path: str) -> tuple[str | None, str | None]:
    """
    Transcribes audio/video media using a local Whisper model.
    Returns: (transcript: str or None, error_message: str or None)

    IMPORTANT: The file at audio_path MUST have the correct media extension
    (e.g. .mp4, .webm, .wav) so that FFmpeg can determine the input format.
    Passing a .tmp file will cause FFmpeg to fail silently.
    """
    enabled = settings.transcription_enabled

    if not enabled:
        return None, "Transcription unavailable: Transcription service not configured"

    _ensure_ffmpeg_on_path()

    try:
        import whisper
        import torch
    except ImportError:
        return None, "Transcription unavailable: Transcription service not fully implemented"

    model = _get_model()
    if model is None:
        return None, "Transcription unavailable: Failed to initialize transcription model"

    try:
        device = "cuda" if torch.cuda.is_available() else "cpu"
        result = model.transcribe(
            audio_path,
            language="en",
            fp16=(device == "cuda")  # fp16=True only on CUDA; CPU requires fp16=False
        )

        transcript = result.get("text", "").strip()

        if not transcript:
            return None, "Transcription produced no speech/text"

        return transcript, None
    except Exception as e:
        # Log the full traceback to backend logs — do NOT expose to user
        logger.error(f"Transcription failed for '{audio_path}': {e}\n{traceback.format_exc()}")
        return None, "Transcription failed due to an internal error"
