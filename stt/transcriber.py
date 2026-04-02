import numpy as np
from faster_whisper import WhisperModel
from utils.logger import get_logger
from core.config_loader import get

logger = get_logger("transcriber")

_model: WhisperModel | None = None


def _get_model() -> WhisperModel:
    global _model
    if _model is None:
        model_size = get("stt", "model", "base")
        device = get("stt", "device", "cpu")
        logger.info(f"Loading Whisper model [bold]{model_size}[/bold] on {device}...")
        _model = WhisperModel(model_size, device=device, compute_type="int8")
        logger.info("Whisper model ready.")
    return _model


def transcribe(audio: np.ndarray) -> str:
    """
    Transcribes a float32 numpy audio array.
    Returns the transcribed text string.
    """
    if audio is None or len(audio) == 0:
        return ""

    model = _get_model()
    language = get("stt", "language", "en")

    segments, info = model.transcribe(
        audio,
        language=language,
        beam_size=5,
        vad_filter=True,
    )

    text = " ".join(seg.text.strip() for seg in segments).strip()

    if text:
        logger.info(f"[bold green]Transcribed:[/bold green] {text}")
    else:
        logger.warning("Transcription returned empty result.")

    return text
