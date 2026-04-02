import numpy as np
import sounddevice as sd
from utils.logger import get_logger
from core.config_loader import get

logger = get_logger("listener")


def record_until_silence() -> np.ndarray:
    """
    Records from mic until silence is detected.
    Returns a float32 numpy array at the configured sample rate.
    """
    sample_rate = get("stt", "sample_rate", 16000)
    silence_threshold = get("stt", "silence_threshold", 0.01)
    silence_duration = get("stt", "silence_duration", 1.5)
    max_seconds = get("stt", "max_record_seconds", 30)

    chunk_size = int(sample_rate * 0.1)   # 100ms chunks
    max_chunks = int(max_seconds / 0.1)
    silence_chunks_needed = int(silence_duration / 0.1)

    frames = []
    silent_chunks = 0
    recording_started = False

    logger.info("[bold cyan]Listening...[/bold cyan] (speak now, stop when silent)")

    with sd.InputStream(samplerate=sample_rate, channels=1, dtype="float32") as stream:
        for _ in range(max_chunks):
            chunk, _ = stream.read(chunk_size)
            rms = float(np.sqrt(np.mean(chunk ** 2)))

            if rms > silence_threshold:
                recording_started = True
                silent_chunks = 0
                frames.append(chunk)
            elif recording_started:
                frames.append(chunk)
                silent_chunks += 1
                if silent_chunks >= silence_chunks_needed:
                    logger.info("Silence detected — stopping recording.")
                    break

    if not frames:
        logger.warning("No audio captured.")
        return np.array([], dtype=np.float32)

    audio = np.concatenate(frames, axis=0).flatten()
    duration = len(audio) / sample_rate
    logger.info(f"Recorded [bold]{duration:.1f}s[/bold] of audio.")
    return audio
