import io
import wave
import threading
import numpy as np
import sounddevice as sd

from tts.base import BaseTTS
from utils.logger import get_logger
from core.config_loader import get

logger = get_logger("tts")


class PiperSpeaker(BaseTTS):
    def __init__(self):
        from piper import PiperVoice

        from piper.config import SynthesisConfig

        model_path = get("tts", "piper_model", "models/en_US-lessac-medium.onnx")
        logger.info(f"Loading Piper voice: [bold]{model_path}[/bold]")
        self.voice = PiperVoice.load(model_path)
        self.sample_rate = self.voice.config.sample_rate
        self.syn_config = SynthesisConfig(
            length_scale=get("tts", "length_scale", 1.0),
            noise_scale=get("tts", "noise_scale", 0.5),
            noise_w_scale=get("tts", "noise_w_scale", 0.8),
            volume=get("tts", "volume", 1.0),
        )
        self._lock = threading.Lock()
        logger.info("Piper TTS ready.")

    def _run(self, text: str):
        with self._lock:
            try:
                buf = io.BytesIO()
                with wave.open(buf, "wb") as wav_file:
                    self.voice.synthesize_wav(text, wav_file, syn_config=self.syn_config)
                buf.seek(0)
                with wave.open(buf, "rb") as wav_file:
                    audio = np.frombuffer(wav_file.readframes(wav_file.getnframes()), dtype=np.int16)
                audio = audio.astype(np.float32) / 32768.0
                sd.play(audio, samplerate=self.sample_rate)
                sd.wait()
            except Exception as e:
                logger.error(f"Piper TTS error: {e}")

    def speak(self, text: str):
        if not text:
            return
        threading.Thread(target=self._run, args=(text,), daemon=True).start()
